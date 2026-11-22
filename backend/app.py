"""
FastAPI Backend Application for Plant Disease Identification.
Exposes REST API endpoints for image upload, inference, disease encyclopedia,
scan history with SQLite, and model evaluation metrics.
"""

import os
import json
import uuid
import shutil
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

try:
    from .diseases_data import DISEASE_INFO, get_disease_details
    from .database import save_scan, get_all_scans, get_scan_by_id, delete_scan, get_stats
    from .model import get_engine, CLASSES
except ImportError:
    from diseases_data import DISEASE_INFO, get_disease_details
    from database import save_scan, get_all_scans, get_scan_by_id, delete_scan, get_stats
    from model import get_engine, CLASSES

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
SAMPLES_DIR = os.path.join(FRONTEND_DIR, "samples")
METRICS_PATH = os.path.join(BASE_DIR, "models", "evaluation_metrics.json")

os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(SAMPLES_DIR, exist_ok=True)

app = FastAPI(
    title="Plant Disease Identification & Treatment Advisor API",
    description="Deep Learning API for identifying plant leaf diseases and providing agricultural solutions.",
    version="1.0.0"
)

# Enable CORS for frontend flexibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/predict")
async def predict_plant_disease(file: UploadFile = File(...)):
    """
    Receives leaf image upload, runs MobileNetV2 inference, stores diagnosis in SQLite,
    and returns comprehensive disease details and solutions.
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be a valid image (JPEG/PNG/WebP).")

    try:
        image_bytes = await file.read()
        if len(image_bytes) == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")

        # Save unique uploaded image
        ext = os.path.splitext(file.filename)[1] or ".jpg"
        unique_filename = f"{uuid.uuid4().hex[:12]}_{int(uuid.uuid1().time)}{ext}"
        saved_file_path = os.path.join(UPLOADS_DIR, unique_filename)
        with open(saved_file_path, "wb") as f:
            f.write(image_bytes)

        image_url = f"/uploads/{unique_filename}"

        # Run inference
        engine = get_engine()
        result = engine.predict(image_bytes)

        # Save scan in SQLite database
        scan_id = save_scan(
            filename=file.filename or unique_filename,
            image_url=image_url,
            predicted_class=result["predicted_class"],
            plant_name=result["plant_name"],
            condition=result["condition"],
            category=result["category"],
            confidence=result["confidence"],
            is_healthy=result["is_healthy"],
            top3_json=json.dumps(result["top_predictions"])
        )

        result["scan_id"] = scan_id
        result["image_url"] = image_url
        result["filename"] = file.filename or unique_filename

        return JSONResponse(content=result)

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")


@app.get("/api/diseases")
def list_all_diseases():
    """List all supported plant disease classes with overview metadata and sample image URL."""
    items = []
    for cls_name in CLASSES:
        info = get_disease_details(cls_name)
        sample_filename = f"{cls_name}.jpg"
        sample_path = os.path.join(SAMPLES_DIR, sample_filename)
        sample_url = f"/samples/{sample_filename}" if os.path.exists(sample_path) else None
        
        items.append({
            "class_id": cls_name,
            "plant": info["plant"],
            "condition": info["condition"],
            "category": info["category"],
            "severity": info["severity"],
            "is_healthy": info["is_healthy"],
            "pathogen": info["pathogen"],
            "sample_url": sample_url
        })
    return items


@app.get("/api/diseases/{class_id}")
def get_disease_by_id(class_id: str):
    """Retrieve full encyclopedia details for a given disease class."""
    if class_id not in DISEASE_INFO:
        raise HTTPException(status_code=404, detail="Disease class not found.")
    info = get_disease_details(class_id)
    sample_filename = f"{class_id}.jpg"
    sample_path = os.path.join(SAMPLES_DIR, sample_filename)
    info["sample_url"] = f"/samples/{sample_filename}" if os.path.exists(sample_path) else None
    return info


@app.get("/api/samples")
def list_sample_images():
    """Return available demo leaf sample images for quick testing."""
    samples = []
    for cls in CLASSES:
        filename = f"{cls}.jpg"
        full_path = os.path.join(SAMPLES_DIR, filename)
        if os.path.exists(full_path):
            info = get_disease_details(cls)
            samples.append({
                "class_id": cls,
                "label": f"{info['plant']} - {info['condition']}",
                "url": f"/samples/{filename}",
                "is_healthy": info["is_healthy"]
            })
    return samples


@app.get("/api/history")
def get_scan_history(limit: int = 50):
    """Retrieve scan history from SQLite database."""
    scans = get_all_scans(limit=limit)
    for s in scans:
        if "top3_json" in s and s["top3_json"]:
            try:
                s["top_predictions"] = json.loads(s["top3_json"])
            except Exception:
                s["top_predictions"] = []
    return scans


@app.delete("/api/history/{scan_id}")
def delete_scan_record(scan_id: int):
    """Delete a scan record from history."""
    success = delete_scan(scan_id)
    if not success:
        raise HTTPException(status_code=404, detail="Record not found.")
    return {"success": True, "message": f"Scan {scan_id} deleted."}


@app.get("/api/stats")
def get_dashboard_stats():
    """Get aggregated statistics of scanned plant leaves."""
    return get_stats()


@app.get("/api/metrics")
def get_evaluation_metrics():
    """Return training and testing evaluation metrics (accuracy, F1, confusion matrix)."""
    if os.path.exists(METRICS_PATH):
        try:
            with open(METRICS_PATH, "r") as f:
                return json.load(f)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error reading metrics: {str(e)}")
    
    return {
        "status": "pending_or_training",
        "message": "Evaluation metrics will be available once model training completes."
    }


# Static file mounts
app.mount("/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")
app.mount("/samples", StaticFiles(directory=SAMPLES_DIR), name="samples")
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="frontend_static")


@app.get("/")
def serve_index():
    """Serve main frontend web page."""
    index_file = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Plant Disease Identification API is running. Frontend index.html not yet found."}

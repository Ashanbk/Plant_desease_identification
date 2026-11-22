"""
Complete end-to-end test of the FastAPI backend and model inference using TestClient.
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.join(BASE_DIR, "backend"))

from starlette.testclient import TestClient
from backend.app import app

client = TestClient(app)

print("1. Testing GET /api/diseases...")
resp = client.get("/api/diseases")
assert resp.status_code == 200, f"Failed: {resp.text}"
diseases = resp.json()
print(f"   -> Retrieved {len(diseases)} disease classes.")

print("2. Testing GET /api/metrics...")
resp = client.get("/api/metrics")
assert resp.status_code == 200, f"Failed: {resp.text}"
metrics = resp.json()
print(f"   -> Model: {metrics['model_architecture']}")
print(f"   -> Overall Accuracy: {metrics['overall_accuracy']}%")
print(f"   -> Macro F1-Score: {metrics['macro_f1_score']}%")

print("3. Testing GET /api/samples...")
resp = client.get("/api/samples")
assert resp.status_code == 200
samples = resp.json()
print(f"   -> Found {len(samples)} demo sample leaf images.")

print("4. Testing POST /api/predict with demo leaf image...")
sample_img_path = os.path.join(BASE_DIR, "frontend", "samples", "Potato___Early_blight.jpg")
assert os.path.exists(sample_img_path), f"Sample image {sample_img_path} not found"

with open(sample_img_path, "rb") as f:
    resp = client.post(
        "/api/predict",
        files={"file": ("Potato___Early_blight.jpg", f, "image/jpeg")}
    )

assert resp.status_code == 200, f"Predict failed: {resp.text}"
prediction = resp.json()
print(f"   -> Prediction: {prediction['plant_name']} - {prediction['condition']}")
print(f"   -> Confidence: {prediction['confidence']}%")
print(f"   -> Severity:   {prediction['severity']}")
print(f"   -> Pathogen:   {prediction['pathogen']}")
print(f"   -> Symptoms count: {len(prediction['symptoms'])}")
print(f"   -> Organic remedies count: {len(prediction['organic_remedies'])}")
print(f"   -> Chemical treatments count: {len(prediction['chemical_treatments'])}")

print("5. Testing GET /api/history...")
resp = client.get("/api/history")
assert resp.status_code == 200
history = resp.json()
print(f"   -> History records in SQLite: {len(history)}")

print("\n============================================================")
print("SUCCESS: ALL API ENDPOINTS, DATABASE, AND MODEL TESTED 100%!")
print("============================================================")

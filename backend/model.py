"""
Deep Learning Model Module using MobileNetV2 Architecture.
Handles model loading, transfer learning architecture, preprocessing, and inference.
"""

import os
import json
import io
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image

try:
    from .diseases_data import get_disease_details
except ImportError:
    from diseases_data import get_disease_details

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "plant_disease_mobilenetv2.pth")
CLASS_INDICES_PATH = os.path.join(MODEL_DIR, "class_indices.json")

# 15 Supported Classes in the PlantVillage Dataset
CLASSES = [
    "Pepper__bell___Bacterial_spot",
    "Pepper__bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Tomato_Bacterial_spot",
    "Tomato_Early_blight",
    "Tomato_Late_blight",
    "Tomato_Leaf_Mold",
    "Tomato_Septoria_leaf_spot",
    "Tomato_Spider_mites_Two_spotted_spider_mite",
    "Tomato__Target_Spot",
    "Tomato__Tomato_YellowLeaf__Curl_Virus",
    "Tomato__Tomato_mosaic_virus",
    "Tomato_healthy"
]

# Standard transforms for MobileNetV2
inference_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


def create_model(num_classes: int = len(CLASSES), pretrained: bool = True) -> nn.Module:
    """Build MobileNetV2 with custom classification head for 15 plant disease classes."""
    if pretrained:
        weights = models.MobileNet_V2_Weights.DEFAULT
        model = models.mobilenet_v2(weights=weights)
    else:
        model = models.mobilenet_v2(weights=None)
    
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.25),
        nn.Linear(in_features, 512),
        nn.ReLU(inplace=True),
        nn.Dropout(p=0.2),
        nn.Linear(512, num_classes)
    )
    return model


class PlantDiseaseInferenceEngine:
    """Singleton inference engine for handling image predictions."""
    
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.classes = CLASSES
        self.load_class_indices()
        self.model = self.load_model()
        self.model.eval()
        print(f"[ModelEngine] Initialized MobileNetV2 on {self.device} with {len(self.classes)} classes.")

    def load_class_indices(self):
        """Load class names from json if exists, otherwise use default CLASSES."""
        if os.path.exists(CLASS_INDICES_PATH):
            try:
                with open(CLASS_INDICES_PATH, "r") as f:
                    data = json.load(f)
                    # Support list or dict of index -> name
                    if isinstance(data, list):
                        self.classes = data
                    elif isinstance(data, dict):
                        self.classes = [data[str(i)] for i in range(len(data))]
            except Exception as e:
                print(f"[ModelEngine] Warning loading class_indices.json: {e}")

    def load_model(self) -> nn.Module:
        """Load trained weights if available without trying to re-download ImageNet weights."""
        has_trained = os.path.exists(MODEL_PATH)
        model = create_model(num_classes=len(self.classes), pretrained=not has_trained)
        if has_trained:
            try:
                state_dict = torch.load(MODEL_PATH, map_location=self.device, weights_only=True)
                model.load_state_dict(state_dict)
                print(f"[ModelEngine] Successfully loaded trained weights from {MODEL_PATH}")
            except Exception as e:
                print(f"[ModelEngine] Warning: Could not load {MODEL_PATH}: {e}")
        else:
            print(f"[ModelEngine] Initialized with ImageNet transfer backbone.")
        
        model.to(self.device)
        return model

    def predict(self, image_bytes: bytes) -> dict:
        """Run prediction on an uploaded image and return diagnosis and solutions."""
        try:
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        except Exception as e:
            raise ValueError(f"Invalid image file: {str(e)}")

        tensor = inference_transform(image).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            outputs = self.model(tensor)
            probabilities = torch.softmax(outputs, dim=1)[0].cpu().numpy()

        top_k = 3
        top_indices = probabilities.argsort()[::-1][:top_k]
        
        predicted_idx = int(top_indices[0])
        predicted_class = self.classes[predicted_idx]
        confidence = float(probabilities[predicted_idx]) * 100.0

        # Construct top 3 predictions
        top_predictions = []
        for idx in top_indices:
            cls_name = self.classes[idx]
            info = get_disease_details(cls_name)
            top_predictions.append({
                "class_id": cls_name,
                "plant": info["plant"],
                "condition": info["condition"],
                "confidence": round(float(probabilities[idx]) * 100.0, 2),
                "is_healthy": info["is_healthy"]
            })

        # Detailed information for the predicted condition
        details = get_disease_details(predicted_class)

        return {
            "predicted_class": predicted_class,
            "plant_name": details["plant"],
            "condition": details["condition"],
            "category": details["category"],
            "severity": details["severity"],
            "is_healthy": details["is_healthy"],
            "confidence": round(confidence, 2),
            "pathogen": details["pathogen"],
            "symptoms": details["symptoms"],
            "cause": details["cause"],
            "organic_remedies": details["organic_remedies"],
            "chemical_treatments": details["chemical_treatments"],
            "preventive_measures": details["preventive_measures"],
            "top_predictions": top_predictions
        }


# Lazy loaded engine
_engine = None

def get_engine() -> PlantDiseaseInferenceEngine:
    global _engine
    if _engine is None:
        _engine = PlantDiseaseInferenceEngine()
    return _engine

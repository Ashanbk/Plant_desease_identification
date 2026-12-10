"""Shared paths, constants, and cached model loader for AgriShield AI."""

import os
import sys
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from backend.diseases_data import DISEASE_INFO, get_disease_details  # noqa: E402
from backend.database import save_scan, get_all_scans, delete_scan, get_stats  # noqa: E402

CLASSES = list(DISEASE_INFO.keys())

SAMPLES_DIR = os.path.join(BASE_DIR, "frontend", "samples")
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
METRICS_PATH = os.path.join(BASE_DIR, "models", "evaluation_metrics.json")
os.makedirs(UPLOADS_DIR, exist_ok=True)

SAMPLE_OPTIONS = [
    ("Potato___Early_blight", "Potato — Early blight (Fungus)"),
    ("Potato___Late_blight", "Potato — Late blight (Water mold)"),
    ("Potato___healthy", "Potato — Healthy leaf"),
    ("Pepper__bell___Bacterial_spot", "Bell pepper — Bacterial spot"),
    ("Pepper__bell___healthy", "Bell pepper — Healthy leaf"),
    ("Tomato_Early_blight", "Tomato — Early blight"),
    ("Tomato_Late_blight", "Tomato — Late blight"),
    ("Tomato_Bacterial_spot", "Tomato — Bacterial spot"),
    ("Tomato_Leaf_Mold", "Tomato — Leaf mold"),
    ("Tomato_Septoria_leaf_spot", "Tomato — Septoria leaf spot"),
    ("Tomato_Spider_mites_Two_spotted_spider_mite", "Tomato — Spider mites"),
    ("Tomato__Target_Spot", "Tomato — Target spot"),
    ("Tomato__Tomato_YellowLeaf__Curl_Virus", "Tomato — Yellow leaf curl virus"),
    ("Tomato__Tomato_mosaic_virus", "Tomato — Mosaic virus"),
    ("Tomato_healthy", "Tomato — Healthy leaf"),
]


@st.cache_resource(max_entries=1)
def load_inference_engine():
    """Load and cache the MobileNetV2 inference engine once per server process."""
    from backend.model import get_engine

    return get_engine()

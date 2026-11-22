# 🌿 AgriShield AI: Plant Disease Identification & Treatment Advisor

An end-to-end Deep Learning Web Application for automated plant leaf disease diagnosis and treatment advisory, built using **MobileNetV2 Transfer Learning**, **FastAPI**, **SQLite**, and **Tailwind CSS**.

Developed for academic research and agricultural decision support based on the **PlantVillage** dataset.

---

## 🎯 Key Capabilities

- **15 Supported Agricultural Conditions** across Bell Pepper, Potato, and Tomato crops.
- **Deep Convolutional Classification**: Uses fine-tuned MobileNetV2 with ImageNet transfer learning.
- **Actionable Agronomic Guidance**: Provides:
  - 🚨 **Visual Symptoms & Pathogen Information**
  - 🍃 **Immediate Organic & Bio-friendly Solutions**
  - 🧪 **Targeted Chemical Treatments & Fungicides**
  - 🛡️ **Long-term Preventive Cultural Farm Practices**
- **Flexible Photo Input**:
  - Drag-and-drop or file upload (JPEG, PNG, WebP)
  - Real-time Webcam capture from mobile or desktop
  - 1-Click Interactive Demo Samples from dataset
- **Diagnostic History Tracking**: Logged locally in an **SQLite** database with past thumbnails and timestamps.
- **Disease Encyclopedia**: Interactive library of all supported crop diseases and pathogens.
- **Model Evaluation Dashboard**: Displays confusion matrix, overall accuracy, per-class precision, recall, and F1-score.

---

## 📊 Dataset & Model Performance

Trained and evaluated on the curated **PlantVillage** dataset:
- **Total Dataset Size**: 20,639 images
- **Architecture**: MobileNetV2 (Feature extractor + Dense classification head)
- **Overall Accuracy**: **94.17%**
- **Macro Precision**: **94.36%**
- **Macro Recall**: **94.17%**
- **Macro F1-Score**: **94.16%**

### Supported Classes
1. **Bell Pepper**
   - Bacterial Spot (*Xanthomonas campestris pv. vesicatoria*)
   - Healthy Leaf
2. **Potato**
   - Early Blight (*Alternaria solani*)
   - Late Blight (*Phytophthora infestans*)
   - Healthy Leaf
3. **Tomato**
   - Bacterial Spot (*Xanthomonas campestris pv. vesicatoria*)
   - Early Blight (*Alternaria solani*)
   - Late Blight (*Phytophthora infestans*)
   - Leaf Mold (*Passalora fulva*)
   - Septoria Leaf Spot (*Septoria lycopersici*)
   - Two-Spotted Spider Mites (*Tetranychus urticae*)
   - Target Spot (*Corynespora cassiicola*)
   - Tomato Yellow Leaf Curl Virus (TYLCV)
   - Tomato Mosaic Virus (ToMV)
   - Healthy Leaf

---

## 🚀 Quick Start Guide

### Option 1: Run with Streamlit (Interactive UI)
Double-click **`run_streamlit.bat`** or execute:
```powershell
.\.venv\Scripts\streamlit.exe run streamlit_app.py
```
Opens in your browser at: **`http://localhost:8501`**

### Option 2: Run with FastAPI + HTML5/Tailwind Web App
Double-click **`run_app.bat`** or execute:
```powershell
python run_app.py
```
Opens in your browser at: **`http://127.0.0.1:8000`**

---

## 📁 Project Structure

```text
miniproject/
├── backend/
│   ├── app.py                 # FastAPI REST API & static file serving
│   ├── model.py               # MobileNetV2 inference engine
│   ├── diseases_data.py       # Knowledge base: symptoms, causes, remedies
│   ├── database.py            # SQLite database schema and queries
│   ├── train.py               # Transfer learning training pipeline
│   ├── prepare_dataset.py     # Dataset extractor from archive.zip
│   └── test_api.py            # Automated test suite
├── frontend/
│   ├── index.html             # Responsive UI with Tailwind & Lucide icons
│   ├── app.js                 # UI logic: upload, camera, API integration
│   ├── style.css              # Custom themes, transitions & print styles
│   └── samples/               # Demo sample images for 1-click testing
├── models/
│   ├── plant_disease_mobilenetv2.pth  # Fine-tuned model weights
│   ├── class_indices.json             # Class index mapping
│   └── evaluation_metrics.json        # Test evaluation report
├── data/
│   ├── dataset/               # Extracted images by class
│   └── scans_history.db       # SQLite database for scan records
├── uploads/                   # User-uploaded images
├── run_app.py                 # Python launcher
├── run_app.bat                # Windows 1-click batch launcher
└── README.md                  # Documentation
```

---

## 🔬 Academic Attribution
Based on research from:
- Mohanty, S. P., Hughes, D. P., & Salathé, M. (2016). *Using Deep Learning for Image-Based Plant Disease Detection*. Frontiers in Plant Science.
- PlantVillage Open Access Repository.

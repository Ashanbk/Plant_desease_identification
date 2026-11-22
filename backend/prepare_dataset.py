"""
Dataset Preparation Script.
Extracts the unique PlantVillage/ directory from archive.zip into data/dataset/
and copies representative demo images to frontend/samples/ for instant testing.
"""

import os
import zipfile
import shutil

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE_PATH = os.path.join(BASE_DIR, "archive.zip")
DATASET_DIR = os.path.join(BASE_DIR, "data", "dataset")
SAMPLES_DIR = os.path.join(BASE_DIR, "frontend", "samples")

os.makedirs(DATASET_DIR, exist_ok=True)
os.makedirs(SAMPLES_DIR, exist_ok=True)

print(f"Opening archive: {ARCHIVE_PATH}")
with zipfile.ZipFile(ARCHIVE_PATH, "r") as z:
    entries = z.namelist()
    
    # Filter for entries strictly starting with 'PlantVillage/' (excluding the lowercase duplicate)
    target_entries = [e for e in entries if e.startswith("PlantVillage/") and not e.endswith("/")]
    print(f"Found {len(target_entries)} images in 'PlantVillage/'. Extracting...")
    
    extracted_counts = {}
    sample_saved = set()

    for i, entry in enumerate(target_entries):
        parts = entry.split("/")
        if len(parts) >= 3:
            class_name = parts[1]
            filename = parts[2]
            
            dest_folder = os.path.join(DATASET_DIR, class_name)
            os.makedirs(dest_folder, exist_ok=True)
            dest_file = os.path.join(dest_folder, filename)
            
            if not os.path.exists(dest_file):
                with z.open(entry) as src, open(dest_file, "wb") as dst:
                    shutil.copyfileobj(src, dst)
            
            extracted_counts[class_name] = extracted_counts.get(class_name, 0) + 1
            
            # Save 1-2 demo sample images per class for web interface quick-testing
            if class_name not in sample_saved:
                sample_path = os.path.join(SAMPLES_DIR, f"{class_name}.jpg")
                if not os.path.exists(sample_path):
                    with z.open(entry) as src, open(sample_path, "wb") as dst:
                        shutil.copyfileobj(src, dst)
                sample_saved.add(class_name)
        
        if (i + 1) % 5000 == 0 or (i + 1) == len(target_entries):
            print(f"Extracted {i + 1}/{len(target_entries)} images...")

print("\nDataset extraction complete!")
print("Classes and image counts:")
for cls, count in sorted(extracted_counts.items()):
    print(f"  - {cls}: {count} images")

print(f"\nSaved {len(sample_saved)} sample images to {SAMPLES_DIR} for interactive UI demo.")

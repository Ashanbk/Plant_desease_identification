"""
Training and Evaluation Pipeline for Plant Disease Identification using MobileNetV2.
Trains transfer learning model, saves weights, computes confusion matrix and classification metrics.
"""

import os
import json
import time
import random
from collections import defaultdict
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from PIL import Image
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

from diseases_data import DISEASE_INFO
from model import create_model, CLASSES

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(BASE_DIR, "data", "dataset")
MODELS_DIR = os.path.join(BASE_DIR, "models")
MODEL_SAVE_PATH = os.path.join(MODELS_DIR, "plant_disease_mobilenetv2.pth")
CLASS_INDICES_PATH = os.path.join(MODELS_DIR, "class_indices.json")
METRICS_PATH = os.path.join(MODELS_DIR, "evaluation_metrics.json")

os.makedirs(MODELS_DIR, exist_ok=True)

# Data transformations
train_transforms = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(15),
    transforms.ColorJitter(brightness=0.1, contrast=0.1),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

val_transforms = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])


class PlantLeafDataset(Dataset):
    """Custom Dataset for Plant Leaf images."""
    def __init__(self, image_paths, labels, transform=None):
        self.image_paths = image_paths
        self.labels = labels
        self.transform = transform

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        path = self.image_paths[idx]
        label = self.labels[idx]
        image = Image.open(path).convert("RGB")
        if self.transform:
            image = self.transform(image)
        return image, label


def prepare_data_splits(max_samples_per_class=120, train_ratio=0.8):
    """Scan dataset folder, balance classes, and split into train and test sets."""
    class_to_idx = {cls: idx for idx, cls in enumerate(CLASSES)}
    class_images = defaultdict(list)

    for cls in CLASSES:
        cls_dir = os.path.join(DATASET_DIR, cls)
        if not os.path.exists(cls_dir):
            continue
        valid_exts = (".jpg", ".jpeg", ".png", ".bmp")
        imgs = [os.path.join(cls_dir, f) for f in os.listdir(cls_dir) if f.lower().endswith(valid_exts)]
        random.seed(42)
        random.shuffle(imgs)
        # Sample up to max_samples_per_class to ensure balanced, fast CPU training
        class_images[cls] = imgs[:max_samples_per_class]

    train_paths, train_labels = [], []
    test_paths, test_labels = [], []

    for cls, paths in class_images.items():
        label = class_to_idx[cls]
        split_idx = int(len(paths) * train_ratio)
        train_paths.extend(paths[:split_idx])
        train_labels.extend([label] * split_idx)
        test_paths.extend(paths[split_idx:])
        test_labels.extend([label] * (len(paths) - split_idx))

    print(f"Data Split Prepared: {len(train_paths)} training images, {len(test_paths)} test images across {len(CLASSES)} classes.")
    return train_paths, train_labels, test_paths, test_labels, class_to_idx


def train_model(epochs=4, batch_size=32, lr=0.001):
    """Train MobileNetV2 with transfer learning and evaluate."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"\n=======================================================")
    print(f"Starting Plant Disease Model Training on: {device}")
    print(f"Architecture: MobileNetV2 (Pre-trained Transfer Learning)")
    print(f"Number of Classes: {len(CLASSES)}")
    print(f"=======================================================\n")

    train_paths, train_labels, test_paths, test_labels, class_to_idx = prepare_data_splits(
        max_samples_per_class=120, train_ratio=0.8
    )

    # Save class indices
    with open(CLASS_INDICES_PATH, "w") as f:
        json.dump(CLASSES, f, indent=2)

    train_dataset = PlantLeafDataset(train_paths, train_labels, transform=train_transforms)
    test_dataset = PlantLeafDataset(test_paths, test_labels, transform=val_transforms)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=0)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False, num_workers=0)

    # Build model
    model = create_model(num_classes=len(CLASSES), pretrained=True)
    model.to(device)

    # Freeze earlier feature extractor layers for fast convergence and stability
    for param in model.features[:14].parameters():
        param.requires_grad = False

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam([
        {'params': model.features[14:].parameters(), 'lr': lr * 0.1},
        {'params': model.classifier.parameters(), 'lr': lr}
    ], weight_decay=1e-4)

    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=2, gamma=0.5)

    history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}

    start_time = time.time()
    for epoch in range(1, epochs + 1):
        epoch_start = time.time()
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0

        for batch_idx, (images, labels) in enumerate(train_loader):
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * images.size(0)
            _, preds = torch.max(outputs, 1)
            correct += (preds == labels).sum().item()
            total += labels.size(0)

            if (batch_idx + 1) % 15 == 0 or (batch_idx + 1) == len(train_loader):
                print(f"Epoch [{epoch}/{epochs}] Batch [{batch_idx + 1}/{len(train_loader)}] Loss: {loss.item():.4f}")

        train_loss = running_loss / total
        train_acc = correct / total
        scheduler.step()

        # Validation phase
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0

        with torch.no_grad():
            for images, labels in test_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)
                val_loss += loss.item() * images.size(0)
                _, preds = torch.max(outputs, 1)
                val_correct += (preds == labels).sum().item()
                val_total += labels.size(0)

        val_loss = val_loss / val_total
        val_acc = val_correct / val_total

        history["train_loss"].append(round(train_loss, 4))
        history["train_acc"].append(round(train_acc * 100, 2))
        history["val_loss"].append(round(val_loss, 4))
        history["val_acc"].append(round(val_acc * 100, 2))

        epoch_duration = time.time() - epoch_start
        print(f"\n--> Epoch {epoch}/{epochs} Complete in {epoch_duration:.1f}s | "
              f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc*100:.2f}% | "
              f"Val Loss: {val_loss:.4f}, Val Acc: {val_acc*100:.2f}%\n")

    total_training_time = time.time() - start_time
    print(f"Training completed in {total_training_time:.1f} seconds. Saving weights to {MODEL_SAVE_PATH}...")
    torch.save(model.state_dict(), MODEL_SAVE_PATH)

    # Full Evaluation on Test Set
    print("\nRunning comprehensive model evaluation on test set...")
    model.eval()
    all_preds = []
    all_targets = []

    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(device)
            outputs = model(images)
            _, preds = torch.max(outputs, 1)
            all_preds.extend(preds.cpu().numpy())
            all_targets.extend(labels.numpy())

    all_preds = np.array(all_preds)
    all_targets = np.array(all_targets)

    # Classification Metrics
    accuracy = float(accuracy_score(all_targets, all_preds))
    precision, recall, f1, support = precision_recall_fscore_support(
        all_targets, all_preds, zero_division=0
    )
    conf_mat = confusion_matrix(all_targets, all_preds, labels=list(range(len(CLASSES))))

    # Per-class metrics
    per_class_metrics = []
    for i, cls in enumerate(CLASSES):
        info = DISEASE_INFO.get(cls, {})
        per_class_metrics.append({
            "class_id": cls,
            "display_name": f"{info.get('plant', 'Crop')} - {info.get('condition', cls)}",
            "is_healthy": info.get("is_healthy", False),
            "precision": round(float(precision[i]) * 100, 2),
            "recall": round(float(recall[i]) * 100, 2),
            "f1_score": round(float(f1[i]) * 100, 2),
            "support": int(support[i])
        })

    macro_precision = float(np.mean(precision)) * 100
    macro_recall = float(np.mean(recall)) * 100
    macro_f1 = float(np.mean(f1)) * 100

    metrics_payload = {
        "model_architecture": "MobileNetV2 (Transfer Learning)",
        "framework": "PyTorch 2.x",
        "dataset": "PlantVillage (Bell Pepper, Potato, Tomato)",
        "num_classes": len(CLASSES),
        "total_dataset_images": 20639,
        "test_samples_evaluated": len(all_targets),
        "overall_accuracy": round(accuracy * 100, 2),
        "macro_precision": round(macro_precision, 2),
        "macro_recall": round(macro_recall, 2),
        "macro_f1_score": round(macro_f1, 2),
        "training_epochs": epochs,
        "training_time_seconds": round(total_training_time, 1),
        "history": history,
        "per_class_metrics": per_class_metrics,
        "confusion_matrix": conf_mat.tolist(),
        "classes": CLASSES
    }

    with open(METRICS_PATH, "w") as f:
        json.dump(metrics_payload, f, indent=2)

    print(f"\n================ Evaluation Summary ================")
    print(f"Overall Accuracy:  {accuracy*100:.2f}%")
    print(f"Macro Precision:   {macro_precision:.2f}%")
    print(f"Macro Recall:      {macro_recall:.2f}%")
    print(f"Macro F1-Score:    {macro_f1:.2f}%")
    print(f"Metrics saved to:  {METRICS_PATH}")
    print(f"====================================================\n")

    return metrics_payload


if __name__ == "__main__":
    train_model(epochs=4, batch_size=32, lr=0.001)

"""Model evaluation and performance report page."""

import json
import os

import pandas as pd
import streamlit as st

from utils.shared import CLASSES, METRICS_PATH

st.caption("Held-out test set evaluation for the MobileNetV2 transfer learning classifier.")

if os.path.exists(METRICS_PATH):
    with open(METRICS_PATH, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    k1.metric("Overall accuracy", f"{metrics['overall_accuracy']}%", border=True)
    k2.metric("Macro F1-score", f"{metrics['macro_f1_score']}%", border=True)
    k3.metric("Macro precision", f"{metrics['macro_precision']}%", border=True)
    k4.metric("Macro recall", f"{metrics['macro_recall']}%", border=True)

    hist = metrics.get("history", {})
    if hist:
        epochs = [f"Epoch {i + 1}" for i in range(len(hist.get("train_loss", [])))]
        c_loss, c_acc = st.columns(2, gap="large")
        with c_loss:
            with st.container(border=True):
                st.subheader("Cross-entropy loss")
                loss_df = pd.DataFrame(
                    {
                        "Train loss": hist.get("train_loss", []),
                        "Validation loss": hist.get("val_loss", []),
                    },
                    index=epochs,
                )
                st.line_chart(loss_df)
        with c_acc:
            with st.container(border=True):
                st.subheader("Accuracy (%)")
                acc_df = pd.DataFrame(
                    {
                        "Train accuracy": hist.get("train_acc", []),
                        "Validation accuracy": hist.get("val_acc", []),
                    },
                    index=epochs,
                )
                st.line_chart(acc_df)

    with st.container(border=True):
        st.subheader("Per-class classification metrics")
        per_df = pd.DataFrame(metrics["per_class_metrics"])
        st.dataframe(
            per_df[["display_name", "precision", "recall", "f1_score", "support"]].rename(
                columns={
                    "display_name": "Condition",
                    "precision": "Precision (%)",
                    "recall": "Recall (%)",
                    "f1_score": "F1-score (%)",
                    "support": "Test samples",
                }
            ),
            hide_index=True,
            width="stretch",
        )

    with st.container(border=True):
        st.subheader("Confusion matrix (actual vs. predicted)")
        conf_df = pd.DataFrame(metrics["confusion_matrix"], index=CLASSES, columns=CLASSES)
        st.dataframe(conf_df, width="stretch")
else:
    st.warning("Evaluation metrics file not found. Run backend/train.py to generate metrics.")

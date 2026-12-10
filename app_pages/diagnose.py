"""Plant disease diagnosis page."""

import hashlib
import json
import os
import uuid
from datetime import datetime

import pandas as pd
import streamlit as st

from utils.shared import (
    SAMPLE_OPTIONS,
    SAMPLES_DIR,
    UPLOADS_DIR,
    load_inference_engine,
    save_scan,
)


def _render_remedy_list(items: list[str], kind: str) -> None:
    """Render a list of treatment or prevention steps using native alerts."""
    if not items:
        st.caption("No items listed for this category.")
        return
    for item in items:
        if kind == "organic":
            st.success(item, icon=":material/eco:")
        elif kind == "chemical":
            st.info(item, icon=":material/science:")
        else:
            st.warning(item, icon=":material/shield:")


def _build_report_text(result: dict) -> str:
    """Format a plain-text diagnostic summary for download."""
    return (
        "AgriShield AI — Plant diagnosis report\n"
        "========================================\n"
        f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"Crop: {result['plant_name']}\n"
        f"Diagnosis: {result['condition']}\n"
        f"Status: {'Healthy' if result['is_healthy'] else 'Diseased'}\n"
        f"Confidence: {result['confidence']:.2f}%\n"
        f"Pathogen: {result['pathogen']}\n"
        f"Severity: {result['severity']}\n\n"
        "Visible symptoms:\n"
        + "\n".join(f"- {s}" for s in result["symptoms"])
        + "\n\nOrganic remedies:\n"
        + "\n".join(f"- {o}" for o in result["organic_remedies"])
        + "\n\nChemical controls:\n"
        + "\n".join(f"- {c}" for c in result["chemical_treatments"])
        + "\n\nPreventive measures:\n"
        + "\n".join(f"- {p}" for p in result["preventive_measures"])
        + "\n"
    )


st.caption(
    "Upload or capture a leaf photo (bell pepper, potato, or tomato) to identify "
    "diseases and view organic, chemical, and preventive remedies."
)

col_input, col_output = st.columns([1, 1.35], gap="large")

image_bytes: bytes | None = None
original_filename = "leaf.jpg"

with col_input:
    with st.container(border=True):
        st.subheader("1. Select leaf photo", icon=":material/add_a_photo:")

        input_mode = st.segmented_control(
            "Input source",
            options=["upload", "camera", "sample"],
            format_func=lambda m: {
                "upload": "Upload photo",
                "camera": "Camera",
                "sample": "Demo sample",
            }[m],
            default="upload",
            key="diagnose_input_mode",
            label_visibility="collapsed",
        )

        if input_mode == "upload":
            uploaded = st.file_uploader(
                "Upload a leaf photo",
                type=["jpg", "jpeg", "png", "webp"],
                key="diagnose_file_uploader",
                label_visibility="collapsed",
            )
            if uploaded is not None:
                image_bytes = uploaded.getvalue()
                original_filename = uploaded.name

        elif input_mode == "camera":
            captured = st.camera_input(
                "Capture leaf photo",
                key="diagnose_camera_input",
                label_visibility="collapsed",
            )
            if captured is not None:
                image_bytes = captured.getvalue()
                original_filename = "camera_snapshot.jpg"

        else:
            sample_choice = st.selectbox(
                "Choose a dataset sample",
                options=SAMPLE_OPTIONS,
                format_func=lambda x: x[1],
                key="diagnose_sample_select",
            )
            sample_path = os.path.join(SAMPLES_DIR, f"{sample_choice[0]}.jpg")
            if os.path.exists(sample_path):
                with open(sample_path, "rb") as f:
                    image_bytes = f.read()
                original_filename = f"{sample_choice[0]}.jpg"

        if image_bytes is not None:
            st.image(
                image_bytes,
                caption=original_filename,
                width="stretch",
                alt="Selected plant leaf specimen",
            )

result: dict | None = None

with col_output:
    with st.container(border=True):
        st.subheader("2. Diagnosis", icon=":material/biotech:")

        if image_bytes is None:
            st.info(
                "Select a leaf photo on the left to inspect its condition and "
                "view recommended treatments.",
                title="Waiting for a leaf image",
                icon=":material/eco:",
            )
            with st.container(horizontal=True):
                st.badge("Bell pepper (2 classes)", color="green")
                st.badge("Potato (3 classes)", color="green")
                st.badge("Tomato (10 classes)", color="green")
        else:
            img_digest = hashlib.sha256(image_bytes).hexdigest()[:16]
            cache_key = f"{img_digest}:{original_filename}"

            if st.session_state.get("last_diagnosed_key") == cache_key:
                result = st.session_state["last_diagnosed_result"]
            else:
                with st.spinner("Analyzing leaf image with MobileNetV2..."):
                    engine = load_inference_engine()
                    result = engine.predict(image_bytes)

                unique_name = f"{uuid.uuid4().hex[:10]}_{original_filename}"
                save_path = os.path.join(UPLOADS_DIR, unique_name)
                with open(save_path, "wb") as f:
                    f.write(image_bytes)

                save_scan(
                    filename=original_filename,
                    image_url=f"/uploads/{unique_name}",
                    predicted_class=result["predicted_class"],
                    plant_name=result["plant_name"],
                    condition=result["condition"],
                    category=result["category"],
                    confidence=result["confidence"],
                    is_healthy=result["is_healthy"],
                    top3_json=json.dumps(result["top_predictions"]),
                )
                st.session_state["last_diagnosed_key"] = cache_key
                st.session_state["last_diagnosed_result"] = result

            with st.container(horizontal=True, vertical_alignment="center"):
                if result["is_healthy"]:
                    st.badge("Healthy specimen", icon=":material/check_circle:", color="green")
                else:
                    st.badge("Infection detected", icon=":material/warning:", color="red")
                st.badge(f"Severity: {result['severity']}", color="orange" if not result["is_healthy"] else "green")

            head_left, head_right = st.columns([2, 1], vertical_alignment="center")
            with head_left:
                st.markdown(f"### {result['plant_name']}")
                st.markdown(f"**{result['condition']}**")
                st.caption(f"Pathogen: {result['pathogen']}")
            with head_right:
                st.metric("Confidence", f"{result['confidence']:.1f}%", border=True)

            st.progress(min(max(result["confidence"] / 100.0, 0.0), 1.0))

            st.markdown("**Top predictions**")
            top_df = pd.DataFrame(
                [
                    {
                        "Condition": f"{p['plant']} — {p['condition']}",
                        "Confidence (%)": p["confidence"],
                        "Status": "Healthy" if p["is_healthy"] else "Diseased",
                    }
                    for p in result["top_predictions"]
                ]
            )
            st.dataframe(
                top_df,
                hide_index=True,
                width="stretch",
                column_config={
                    "Confidence (%)": st.column_config.ProgressColumn(
                        "Confidence",
                        min_value=0,
                        max_value=100,
                        format="%.1f%%",
                    )
                },
            )

if result is not None:
    with st.container(border=True):
        st.subheader("3. Treatment and prevention guide", icon=":material/healing:")

        tab_org, tab_chem, tab_prev, tab_sym = st.tabs(
            [
                "Organic remedies",
                "Chemical sprays",
                "Prevention",
                "Symptoms & cause",
            ]
        )

        with tab_org:
            st.caption("Natural and bio-friendly treatments suitable for gardens and early outbreaks.")
            _render_remedy_list(result["organic_remedies"], "organic")

        with tab_chem:
            st.caption("Targeted fungicides or bactericides for severe agricultural outbreaks.")
            _render_remedy_list(result["chemical_treatments"], "chemical")
            st.caption("Always follow label instructions and pre-harvest intervals (PHI).")

        with tab_prev:
            st.caption("Long-term agronomic practices to protect future crops.")
            _render_remedy_list(result["preventive_measures"], "prevention")

        with tab_sym:
            st.markdown("**Visible indicators**")
            for sym in result["symptoms"]:
                st.markdown(f"- {sym}")
            st.info(result["cause"], title="Biological cause", icon=":material/biotech:")

        st.download_button(
            label="Download diagnostic report",
            data=_build_report_text(result),
            file_name=f"prescription_{result['predicted_class']}.txt",
            mime="text/plain",
            icon=":material/download:",
            type="primary",
        )

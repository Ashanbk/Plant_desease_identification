"""
AgriShield AI - Plant Disease Identification & Treatment Advisor
Ultra-Intuitive, Easy-to-Understand Streamlit Web Application for Farmers, Students, and Researchers.
"""

import os
import sys
import json
import uuid
from datetime import datetime
from PIL import Image
import pandas as pd
import streamlit as st

# Setup paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.join(BASE_DIR, "backend"))

from backend.model import get_engine, CLASSES
from backend.diseases_data import DISEASE_INFO, get_disease_details
from backend.database import save_scan, get_all_scans, delete_scan, get_stats

SAMPLES_DIR = os.path.join(BASE_DIR, "frontend", "samples")
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
METRICS_PATH = os.path.join(BASE_DIR, "models", "evaluation_metrics.json")
os.makedirs(UPLOADS_DIR, exist_ok=True)

# Page Setup
st.set_page_config(
    page_title="AgriShield AI - Easy Plant Doctor",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Clean Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@600;700&display=swap');

    html, body, [class*="css"], [class*="st-"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }

    #MainMenu, footer, header[data-testid="stHeader"] {
        visibility: hidden;
    }

    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1200px;
    }

    /* Big Friendly Welcome Banner */
    .app-hero {
        background: linear-gradient(135deg, #064e3b 0%, #15803d 60%, #16a34a 100%);
        border-radius: 20px;
        padding: 2rem 2.2rem;
        color: white;
        margin-bottom: 1.8rem;
        box-shadow: 0 10px 25px -5px rgba(21, 128, 61, 0.25);
    }
    .app-hero h1 {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.2rem;
        font-weight: 800;
        margin-bottom: 0.4rem;
        color: #ffffff;
    }
    .app-hero p {
        font-size: 1rem;
        color: #dcfce7;
        margin: 0;
        max-width: 750px;
        line-height: 1.5;
    }

    /* Step Badge */
    .step-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background-color: #f0fdf4;
        border: 1px solid #bbf7d0;
        color: #166534;
        font-size: 0.8rem;
        font-weight: 700;
        padding: 4px 12px;
        border-radius: 9999px;
        text-transform: uppercase;
        margin-bottom: 0.6rem;
    }

    /* Clean Card Container */
    .clean-box {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 18px;
        padding: 1.5rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.03);
        margin-bottom: 1.2rem;
    }

    /* Big Status Badges */
    .verdict-healthy {
        background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%);
        border: 2px solid #22c55e;
        border-radius: 16px;
        padding: 1.2rem;
        color: #14532d;
        margin-bottom: 1rem;
    }
    .verdict-diseased {
        background: linear-gradient(135deg, #ffe4e6 0%, #fecdd3 100%);
        border: 2px solid #f43f5e;
        border-radius: 16px;
        padding: 1.2rem;
        color: #881337;
        margin-bottom: 1rem;
    }

    .verdict-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.6rem;
        font-weight: 800;
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 0.2rem;
    }

    /* Action Plan Cards */
    .plan-card {
        border-radius: 14px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
        border-left: 5px solid;
    }
    .plan-immediate {
        background: #fff7ed;
        border-left-color: #ea580c;
        color: #7c2d12;
    }
    .plan-organic {
        background: #f0fdf4;
        border-left-color: #16a34a;
        color: #14532d;
    }
    .plan-chemical {
        background: #eff6ff;
        border-left-color: #2563eb;
        color: #1e3a8a;
    }
    .plan-prevent {
        background: #fefce8;
        border-left-color: #ca8a04;
        color: #713f12;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #f8fafc;
        padding: 6px;
        border-radius: 14px;
        border: 1px solid #e2e8f0;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 8px 20px;
        font-size: 0.9rem;
        font-weight: 600;
        color: #475569;
        border: none !important;
        background: transparent;
    }
    .stTabs [aria-selected="true"] {
        background-color: #16a34a !important;
        color: #ffffff !important;
        box-shadow: 0 4px 6px -1px rgba(22, 163, 74, 0.25);
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_inference_engine():
    """Load and cache the PyTorch MobileNetV2 model engine."""
    return get_engine()


# ==============================================================================
# SIDEBAR
# ==============================================================================
with st.sidebar:
    st.markdown("""
    <div style="display: flex; align-items: center; gap: 10px; padding-bottom: 0.8rem; border-bottom: 1px solid #e2e8f0; margin-bottom: 1rem;">
        <div style="font-size: 2rem;">🌿</div>
        <div>
            <div style="font-family: 'Space Grotesk', sans-serif; font-size: 1.25rem; font-weight: 800; color: #14532d; line-height: 1;">
                AgriShield <span style="color: #16a34a;">AI</span>
            </div>
            <div style="font-size: 0.75rem; color: #64748b; font-weight: 500;">Easy Plant Doctor</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    nav = st.radio(
        "Navigation Menu:",
        [
            "🔍 Diagnose Plant",
            "📚 Crop Disease Guide",
            "🕒 My Past Scans",
            "📊 AI Accuracy & Metrics",
            "ℹ️ About Project"
        ],
        index=0
    )

    st.markdown("---")
    st.markdown("#### 🌾 Supported Crops")
    st.markdown("""
    - 🌶️ **Bell Pepper** (Bacterial Spot, Healthy)
    - 🥔 **Potato** (Early Blight, Late Blight, Healthy)
    - 🍅 **Tomato** (10 Conditions: Blight, Mold, Virus, Spider Mites, Healthy)
    """)

    st.markdown("---")
    st.caption("College Mini Project 2026–2027\nT John Institute of Technology")


# ==============================================================================
# TAB 1: DIAGNOSE PLANT (SUPER INTUITIVE 3-STEP WORKFLOW)
# ==============================================================================
if nav == "🔍 Diagnose Plant":

    # Banner
    st.markdown("""
    <div class="app-hero">
        <span style="background: rgba(255,255,255,0.2); padding: 4px 12px; border-radius: 9999px; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;">
            ✨ Free AI Plant Doctor
        </span>
        <h1 style="margin-top: 0.5rem;">Identify Plant Diseases in 3 Simple Steps</h1>
        <p>Take or upload a picture of an infected leaf. Our AI immediately tells you what disease your crop has and provides clear, step-by-step solutions to cure it.</p>
    </div>
    """, unsafe_allow_html=True)

    # 3 Steps Overview Cards
    c1, c2, c3 = st.columns(3)
    c1.info("📷 **Step 1:** Upload or snap a leaf photo")
    c2.info("⚡ **Step 2:** AI identifies disease in 1 second")
    c3.info("💊 **Step 3:** Get organic & chemical cures")

    st.markdown("<br>", unsafe_allow_html=True)

    # Input Section
    col_input, col_result = st.columns([1, 1.25], gap="large")

    image_bytes = None
    original_filename = "leaf_image.jpg"

    with col_input:
        st.markdown('<div class="step-badge">STEP 1: PROVIDE LEAF PHOTO</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-family: \'Space Grotesk\', sans-serif; font-size: 1.2rem; font-weight: 700; color: #0f172a; margin-bottom: 0.6rem;">How would you like to provide the leaf photo?</div>', unsafe_allow_html=True)

        mode_tab = st.tabs(["📁 Upload Image", "📷 Use Camera", "🧪 1-Click Samples"])

        with mode_tab[0]:
            st.markdown("<p style='font-size: 0.85rem; color: #64748b;'>Select any leaf photo saved on your computer or phone:</p>", unsafe_allow_html=True)
            uploaded_file = st.file_uploader(
                "Choose photo (JPG, PNG, WebP):",
                type=["jpg", "jpeg", "png", "webp"],
                key="main_uploader",
                label_visibility="collapsed"
            )
            if uploaded_file is not None:
                image_bytes = uploaded_file.read()
                original_filename = uploaded_file.name

        with mode_tab[1]:
            st.markdown("<p style='font-size: 0.85rem; color: #64748b;'>Snap a live photo of the leaf using your webcam or phone camera:</p>", unsafe_allow_html=True)
            camera_file = st.camera_input("Take photo of leaf", key="main_cam", label_visibility="collapsed")
            if camera_file is not None:
                image_bytes = camera_file.read()
                original_filename = "camera_snapshot.jpg"

        with mode_tab[2]:
            st.markdown("<p style='font-size: 0.85rem; color: #64748b;'>No leaf photo handy? Click any sample below to test immediately:</p>", unsafe_allow_html=True)
            sample_choices = [
                ("Potato___Early_blight", "🥔 Potato — Early Blight (Alternaria solani)"),
                ("Potato___Late_blight", "🥔 Potato — Late Blight (Phytophthora infestans)"),
                ("Potato___healthy", "🥔 Potato — Healthy Leaf"),
                ("Pepper__bell___Bacterial_spot", "🌶️ Bell Pepper — Bacterial Spot"),
                ("Pepper__bell___healthy", "🌶️ Bell Pepper — Healthy Leaf"),
                ("Tomato_Early_blight", "🍅 Tomato — Early Blight"),
                ("Tomato_Late_blight", "🍅 Tomato — Late Blight"),
                ("Tomato_Bacterial_spot", "🍅 Tomato — Bacterial Spot"),
                ("Tomato_Leaf_Mold", "🍅 Tomato — Leaf Mold"),
                ("Tomato_Septoria_leaf_spot", "🍅 Tomato — Septoria Leaf Spot"),
                ("Tomato_Spider_mites_Two_spotted_spider_mite", "🍅 Tomato — Spider Mite Infestation"),
                ("Tomato__Target_Spot", "🍅 Tomato — Target Spot"),
                ("Tomato__Tomato_YellowLeaf__Curl_Virus", "🍅 Tomato — Yellow Leaf Curl Virus"),
                ("Tomato__Tomato_mosaic_virus", "🍅 Tomato — Mosaic Virus"),
                ("Tomato_healthy", "🍅 Tomato — Healthy Leaf")
            ]
            picked = st.selectbox("Select sample leaf:", sample_choices, format_func=lambda x: x[1])
            if st.button("🧪 Test This Sample Now", type="primary", use_container_width=True):
                path = os.path.join(SAMPLES_DIR, f"{picked[0]}.jpg")
                if os.path.exists(path):
                    with open(path, "rb") as f:
                        image_bytes = f.read()
                    original_filename = f"{picked[0]}.jpg"
                    st.session_state["active_sample_bytes"] = image_bytes
                    st.session_state["active_sample_name"] = original_filename

            if "active_sample_bytes" in st.session_state and image_bytes is None:
                image_bytes = st.session_state["active_sample_bytes"]
                original_filename = st.session_state.get("active_sample_name", "sample.jpg")

    # Diagnosis Output Section
    with col_result:
        st.markdown('<div class="step-badge">STEP 2 & 3: DIAGNOSIS & REMEDIES</div>', unsafe_allow_html=True)

        if image_bytes is not None:
            with st.spinner("AI is examining leaf features..."):
                engine = load_inference_engine()
                result = engine.predict(image_bytes)

            # Save locally for history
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
                top3_json=json.dumps(result["top_predictions"])
            )

            # Big Verdict Banner
            if result["is_healthy"]:
                st.markdown(f"""
                <div class="verdict-healthy">
                    <div class="verdict-title">🌿 Great News! Plant is Healthy</div>
                    <div style="font-size: 1.15rem; font-weight: 700; color: #166534;">{result['plant_name']}</div>
                    <p style="margin: 0.3rem 0 0 0; font-size: 0.92rem; color: #14532d;">
                        No signs of infection or fungal damage detected. Your crop appears vigorous and thriving!
                    </p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="verdict-diseased">
                    <div class="verdict-title">⚠️ Disease Detected!</div>
                    <div style="font-size: 1.3rem; font-weight: 800; color: #881337;">{result['plant_name']} — {result['condition']}</div>
                    <div style="font-size: 0.85rem; color: #9f1239; margin-top: 0.2rem;">
                        <strong>Pathogen:</strong> <em>{result['pathogen']}</em> | <strong>Severity:</strong> {result['severity']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # Two sub-columns: Photo + Certainty
            c_img, c_cert = st.columns([1, 1.4])
            with c_img:
                st.image(image_bytes, caption="Uploaded Leaf Specimen", use_container_width=True)
            with c_cert:
                st.markdown(f"#### AI Certainty: `{result['confidence']:.1f}%`")
                st.progress(result['confidence'] / 100.0)

                st.markdown("<p style='font-size: 0.78rem; font-weight: 700; text-transform: uppercase; color: #64748b; margin-top: 0.8rem;'>Top Probable Matches:</p>", unsafe_allow_html=True)
                for item in result["top_predictions"]:
                    st.markdown(f"""
                    <div style="display: flex; justify-content: space-between; font-size: 0.82rem; margin-bottom: 2px;">
                        <span>{'🌿' if item['is_healthy'] else '⚠️'} <strong>{item['condition']}</strong></span>
                        <span style="font-weight: 700;">{item['confidence']}%</span>
                    </div>
                    """, unsafe_allow_html=True)

        else:
            st.markdown("""
            <div class="clean-box" style="text-align: center; padding: 3rem 1.5rem; border: 2px dashed #cbd5e1;">
                <div style="font-size: 3rem; margin-bottom: 0.5rem;">🍃</div>
                <div style="font-family: 'Space Grotesk', sans-serif; font-size: 1.25rem; font-weight: 700; color: #0f172a; margin-bottom: 0.3rem;">
                    Waiting for Leaf Photo...
                </div>
                <p style="font-size: 0.9rem; color: #64748b; max-width: 380px; margin: 0 auto;">
                    Select an image from Step 1 on the left. The diagnosis, severity, and instant cure guide will appear here.
                </p>
            </div>
            """, unsafe_allow_html=True)

    # Step 3: Complete Action Plan & Treatment Prescriptions
    if image_bytes is not None and "result" in locals():
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="step-badge">YOUR STEP-BY-STEP CURE & PREVENTION GUIDE</div>', unsafe_allow_html=True)
        st.markdown('### 🩺 How to Treat and Protect Your Plant')

        t1, t2, t3, t4 = st.tabs([
            "🚨 Immediate Action",
            "🌿 Organic & Home Remedies",
            "🧪 Chemical Sprays (Medicine)",
            "🛡️ How to Prevent in Future"
        ])

        with t1:
            st.markdown("""
            <div class="plan-card plan-immediate">
                <strong style="font-size: 1.05rem;">⚡ What You Must Do Immediately:</strong>
                <ul style="margin: 0.5rem 0 0 1rem; line-height: 1.6;">
                    <li><strong>Isolate infected foliage:</strong> Carefully prune off and bag severely spotted leaves so wind or water doesn't spread spores to neighbors.</li>
                    <li><strong>Stop overhead watering:</strong> Water strictly at the soil level using drip or cups. Wet leaves let bacteria and fungi multiply.</li>
                    <li><strong>Sanitize hands and pruners:</strong> Wipe cutting shears with rubbing alcohol between plants.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("#### 🔬 Visible Symptoms to Look For:")
            for sym in result["symptoms"]:
                st.markdown(f"- **{sym}**")

            st.markdown("#### 🌤️ Why Did This Happen? (Biological Cause):")
            st.info(result["cause"])

        with t2:
            st.markdown("#### 🌿 Safe, Natural & Organic Remedies")
            st.markdown("<p style='font-size: 0.88rem; color: #64748b;'>Recommended for home gardens, organic farming, and early-stage infections:</p>", unsafe_allow_html=True)
            for org in result["organic_remedies"]:
                st.markdown(f"""
                <div class="plan-card plan-organic">
                    <strong>🌱 {org}</strong>
                </div>
                """, unsafe_allow_html=True)

        with t3:
            st.markdown("#### 🧪 Targeted Chemical Treatments (For Severe Field Outbreaks)")
            st.markdown("<p style='font-size: 0.88rem; color: #64748b;'>Use these active fungicide/bactericide ingredients if organic remedies are insufficient:</p>", unsafe_allow_html=True)
            for chem in result["chemical_treatments"]:
                st.markdown(f"""
                <div class="plan-card plan-chemical">
                    <strong>🔬 {chem}</strong>
                </div>
                """, unsafe_allow_html=True)
            st.warning("⚠️ **Safety Warning:** Always wear gloves and a mask when applying chemical sprays. Strictly observe Pre-Harvest Intervals (PHI) before eating harvested produce.")

        with t4:
            st.markdown("#### 🛡️ Best Farming Practices to Stop Re-Infection")
            for prev in result["preventive_measures"]:
                st.markdown(f"""
                <div class="plan-card plan-prevent">
                    <strong>🛡️ {prev}</strong>
                </div>
                """, unsafe_allow_html=True)

        # Download / Print Report
        st.markdown("<br>", unsafe_allow_html=True)
        report_text = f"""============================================================
AGRISHIELD AI - PLANT DOCTOR DIAGNOSIS REPORT
============================================================
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Plant: {result['plant_name']}
Diagnosis: {result['condition']}
Status: {'HEALTHY' if result['is_healthy'] else 'DISEASED'}
AI Confidence: {result['confidence']:.2f}%
Severity: {result['severity']}
Pathogen: {result['pathogen']}

VISIBLE SYMPTOMS:
{chr(10).join(['• ' + s for s in result['symptoms']])}

CAUSE:
{result['cause']}

RECOMMENDED ORGANIC REMEDIES:
{chr(10).join(['✓ ' + o for o in result['organic_remedies']])}

TARGETED CHEMICAL TREATMENTS:
{chr(10).join(['• ' + c for c in result['chemical_treatments']])}

FUTURE PREVENTION:
{chr(10).join(['• ' + p for p in result['preventive_measures']])}
============================================================
"""
        st.download_button(
            label="📥 Download Doctor's Prescription Report (.txt)",
            data=report_text,
            file_name=f"Plant_Prescription_{result['predicted_class']}.txt",
            mime="text/plain",
            type="primary"
        )


# ==============================================================================
# TAB 2: CROP DISEASE GUIDE
# ==============================================================================
elif nav == "📚 Crop Disease Guide":
    st.markdown("""
    <div class="app-hero">
        <span style="background: rgba(255,255,255,0.2); padding: 4px 12px; border-radius: 9999px; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;">
            📖 Complete Reference Guide
        </span>
        <h1 style="margin-top: 0.5rem;">Visual Plant Disease Encyclopedia</h1>
        <p>Browse real pictures and treatment guides for all 15 supported crop diseases across Bell Pepper, Potato, and Tomato.</p>
    </div>
    """, unsafe_allow_html=True)

    f_col1, f_col2 = st.columns([1, 2])
    with f_col1:
        crop_sel = st.selectbox("Filter Crop:", ["All Crops (15 Conditions)", "Bell Pepper", "Potato", "Tomato"])
    with f_col2:
        search_txt = st.text_input("Quick Search (e.g. Blight, Virus, Mold):", placeholder="Type condition or symptom...")

    classes_to_show = CLASSES
    if "Bell Pepper" in crop_sel:
        classes_to_show = [c for c in classes_to_show if "pepper" in c.lower()]
    elif "Potato" in crop_sel:
        classes_to_show = [c for c in classes_to_show if "potato" in c.lower()]
    elif "Tomato" in crop_sel:
        classes_to_show = [c for c in classes_to_show if "tomato" in c.lower()]

    if search_txt.strip():
        stxt = search_txt.lower()
        classes_to_show = [
            c for c in classes_to_show 
            if stxt in c.lower() or stxt in DISEASE_INFO.get(c, {}).get("condition", "").lower() or stxt in DISEASE_INFO.get(c, {}).get("pathogen", "").lower()
        ]

    st.markdown(f"**Found {len(classes_to_show)} plant conditions:**")
    grid_cols = st.columns(3)

    for i, cls in enumerate(classes_to_show):
        info = get_disease_details(cls)
        sample_path = os.path.join(SAMPLES_DIR, f"{cls}.jpg")
        col = grid_cols[i % 3]

        with col:
            st.markdown(f"""
            <div class="clean-box">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.4rem;">
                    <span style="font-size: 0.72rem; font-weight: 700; text-transform: uppercase; padding: 2px 8px; border-radius: 9999px; background: {'#dcfce7; color: #15803d;' if info['is_healthy'] else '#ffe4e6; color: #be123c;'}">
                        {'Healthy' if info['is_healthy'] else 'Diseased'}
                    </span>
                    <span style="font-size: 0.75rem; color: #64748b;">{info['severity']}</span>
                </div>
                <div style="font-size: 1.05rem; font-weight: 800; color: #0f172a;">{info['plant']}</div>
                <div style="font-size: 0.95rem; font-weight: 700; color: #16a34a; margin-bottom: 0.4rem;">{info['condition']}</div>
            """, unsafe_allow_html=True)

            if os.path.exists(sample_path):
                st.image(sample_path, use_container_width=True)

            with st.expander("📖 Symptoms & Remedies"):
                st.markdown("**Key Symptoms:**")
                for s in info["symptoms"][:2]:
                    st.markdown(f"- {s}")
                st.markdown("**Best Solution:**")
                if info["organic_remedies"]:
                    st.success(info["organic_remedies"][0])
                if info["chemical_treatments"]:
                    st.info(info["chemical_treatments"][0])

            st.markdown("</div>", unsafe_allow_html=True)


# ==============================================================================
# TAB 3: PAST SCANS
# ==============================================================================
elif nav == "🕒 My Past Scans":
    st.markdown("""
    <div class="app-hero">
        <span style="background: rgba(255,255,255,0.2); padding: 4px 12px; border-radius: 9999px; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;">
            📁 Local SQLite Database
        </span>
        <h1 style="margin-top: 0.5rem;">Your Plant Scan History</h1>
        <p>All your leaf scans are saved locally so you can monitor plant health over time.</p>
    </div>
    """, unsafe_allow_html=True)

    stats = get_stats()
    s1, s2, s3 = st.columns(3)
    s1.metric("Total Scans Taken", stats["total_scans"])
    s2.metric("Healthy Leaves", stats["healthy_scans"])
    s3.metric("Diseases Found", stats["diseased_scans"])

    scans = get_all_scans(limit=50)
    if scans:
        history_table = []
        for s in scans:
            history_table.append({
                "Scan #": s["id"],
                "Date & Time": s["timestamp"],
                "Crop": s["plant_name"],
                "Diagnosis": s["condition"],
                "Certainty": f"{s['confidence']:.1f}%",
                "Status": "Healthy" if s["is_healthy"] else "Infected"
            })
        st.dataframe(pd.DataFrame(history_table), use_container_width=True, hide_index=True)

        dcol, _ = st.columns([1, 2])
        with dcol:
            del_id = st.number_input("Delete Scan ID:", min_value=1, step=1)
            if st.button("Delete Record"):
                if delete_scan(int(del_id)):
                    st.success(f"Record #{del_id} deleted!")
                    st.rerun()
                else:
                    st.error("Scan ID not found.")
    else:
        st.info("No scans recorded yet. Go to 'Diagnose Plant' to make your first scan!")


# ==============================================================================
# TAB 4: ACCURACY & METRICS
# ==============================================================================
elif nav == "📊 AI Accuracy & Metrics":
    st.markdown("""
    <div class="app-hero">
        <span style="background: rgba(255,255,255,0.2); padding: 4px 12px; border-radius: 9999px; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;">
            🔬 Academic Verification
        </span>
        <h1 style="margin-top: 0.5rem;">AI Accuracy & Evaluation Report</h1>
        <p>Scientific evaluation of the MobileNetV2 model evaluated on unseen test images from the PlantVillage dataset.</p>
    </div>
    """, unsafe_allow_html=True)

    if os.path.exists(METRICS_PATH):
        with open(METRICS_PATH, "r") as f:
            metrics = json.load(f)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Overall Accuracy", f"{metrics['overall_accuracy']}%")
        m2.metric("Macro F1-Score", f"{metrics['macro_f1_score']}%")
        m3.metric("Macro Precision", f"{metrics['macro_precision']}%")
        m4.metric("Macro Recall", f"{metrics['macro_recall']}%")

        st.markdown("---")
        st.subheader("Training Learning Curves")
        hist = metrics.get("history", {})
        if hist:
            c_loss, c_acc = st.columns(2)
            with c_loss:
                st.markdown("**Error Reduction (Loss)**")
                st.line_chart(pd.DataFrame({
                    "Train Loss": hist.get("train_loss", []),
                    "Val Loss": hist.get("val_loss", [])
                }))
            with c_acc:
                st.markdown("**Accuracy Increase (%)**")
                st.line_chart(pd.DataFrame({
                    "Train Accuracy": hist.get("train_acc", []),
                    "Val Accuracy": hist.get("val_acc", [])
                }))

        st.markdown("---")
        st.subheader("Performance Breakdown Per Disease Class")
        per_class_df = pd.DataFrame(metrics["per_class_metrics"])
        st.dataframe(per_class_df[["display_name", "precision", "recall", "f1_score", "support"]].rename(columns={
            "display_name": "Condition",
            "precision": "Precision (%)",
            "recall": "Recall (%)",
            "f1_score": "F1-Score (%)",
            "support": "Test Images Evaluated"
        }), use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("Confusion Matrix (Actual vs Predicted)")
        conf_mat = pd.DataFrame(metrics["confusion_matrix"], index=CLASSES, columns=CLASSES)
        st.dataframe(conf_mat, use_container_width=True)


# ==============================================================================
# TAB 5: ABOUT PROJECT
# ==============================================================================
elif nav == "ℹ️ About Project":
    st.markdown("""
    <div class="app-hero">
        <span style="background: rgba(255,255,255,0.2); padding: 4px 12px; border-radius: 9999px; font-size: 0.75rem; font-weight: 700; text-transform: uppercase;">
            🎓 Academic Information
        </span>
        <h1 style="margin-top: 0.5rem;">About AgriShield AI</h1>
        <p>A web-based deep learning platform for automated crop disease screening and remedy recommendations.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="clean-box">
        <h3>Project Details</h3>
        <p><strong>Title:</strong> Plant Disease Identification Using Deep Learning and Web-Based Image Classification</p>
        <p><strong>Institution:</strong> T John Institute of Technology</p>
        <p><strong>Department:</strong> Computer Science and Engineering / Information Technology</p>
        <p><strong>Academic Year:</strong> 2026–2027</p>
        <p><strong>Model:</strong> MobileNetV2 with Transfer Learning</p>
        <p><strong>Dataset:</strong> PlantVillage Open Access Dataset (20,639 images, 15 classes)</p>
        <p><strong>Technologies:</strong> Python, PyTorch, Streamlit, FastAPI, SQLite, Tailwind CSS</p>
    </div>
    """, unsafe_allow_html=True)

"""
AgriShield AI — Plant Disease Identification & Treatment Advisor.
Entrypoint using native top navigation and clean green & white theme.
"""

import streamlit as st

st.set_page_config(
    page_title="AgriShield AI — Plant Disease Doctor",
    page_icon=":material/eco:",
    layout="wide",
)

st.logo(":material/eco:", size="large")

pages = [
    st.Page(
        "app_pages/diagnose.py",
        title="Diagnose plant",
        icon=":material/eco:",
        help="Upload or capture a leaf photo to identify diseases and view remedies.",
        default=True,
    ),
    st.Page(
        "app_pages/library.py",
        title="Disease guide",
        icon=":material/menu_book:",
        help="Browse symptoms, pathogens, and treatments for all 15 supported conditions.",
    ),
    st.Page(
        "app_pages/history.py",
        title="Past scans",
        icon=":material/history:",
        help="Review and manage previously diagnosed leaf scans stored in SQLite.",
    ),
    st.Page(
        "app_pages/metrics.py",
        title="AI metrics",
        icon=":material/analytics:",
        help="Inspect MobileNetV2 test accuracy, loss curves, and confusion matrix.",
    ),
    st.Page(
        "app_pages/about.py",
        title="About",
        icon=":material/info:",
        help="Project details, dataset overview, and academic references.",
    ),
]

current_page = st.navigation(pages, position="top")

st.title(current_page.title, icon=current_page.icon)
current_page.run()

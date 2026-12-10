"""Crop disease knowledge guide page."""

import os
import streamlit as st

from utils.shared import CLASSES, DISEASE_INFO, SAMPLES_DIR, get_disease_details

st.caption("Visual encyclopedia of symptoms and treatments across all 15 supported classes.")

with st.container(horizontal=True, vertical_alignment="bottom"):
    crop_filter = st.segmented_control(
        "Filter by crop",
        options=["All", "Bell pepper", "Potato", "Tomato"],
        default="All",
        key="library_crop_filter",
    )
    search_query = st.text_input(
        "Search condition or pathogen",
        placeholder="e.g. blight, virus, Alternaria...",
        key="library_search",
    )

filtered = CLASSES
if crop_filter == "Bell pepper":
    filtered = [c for c in filtered if "pepper" in c.lower()]
elif crop_filter == "Potato":
    filtered = [c for c in filtered if "potato" in c.lower()]
elif crop_filter == "Tomato":
    filtered = [c for c in filtered if "tomato" in c.lower()]

if search_query.strip():
    q = search_query.strip().lower()
    filtered = [
        c
        for c in filtered
        if q in c.lower()
        or q in DISEASE_INFO.get(c, {}).get("condition", "").lower()
        or q in DISEASE_INFO.get(c, {}).get("pathogen", "").lower()
    ]

st.caption(f"Showing {len(filtered)} of {len(CLASSES)} conditions")

if not filtered:
    st.info("No matching conditions found. Try clearing the search filter.")
else:
    cols = st.columns(3, gap="medium")
    for idx, cls in enumerate(filtered):
        info = get_disease_details(cls)
        sample_path = os.path.join(SAMPLES_DIR, f"{cls}.jpg")
        with cols[idx % 3]:
            with st.container(border=True):
                with st.container(horizontal=True, vertical_alignment="center"):
                    if info["is_healthy"]:
                        st.badge("Healthy", icon=":material/check_circle:", color="green")
                    else:
                        st.badge("Diseased", icon=":material/warning:", color="red")
                    st.caption(info["severity"])

                st.markdown(f"**{info['plant']}**")
                st.markdown(f":green[**{info['condition']}**]")
                st.caption(info["pathogen"])

                if os.path.exists(sample_path):
                    st.image(
                        sample_path,
                        width="stretch",
                        alt=f"{info['plant']} - {info['condition']}",
                    )

                exp = st.expander(
                    "Symptoms & remedies",
                    icon=":material/medical_information:",
                    on_change="rerun",
                    key=f"lib_exp_{cls}",
                )
                if exp.open:
                    with exp:
                        st.markdown("**Key symptoms**")
                        for sym in info["symptoms"][:3]:
                            st.markdown(f"- {sym}")
                        if info["organic_remedies"]:
                            st.success(info["organic_remedies"][0], icon=":material/eco:")
                        if info["chemical_treatments"]:
                            st.info(info["chemical_treatments"][0], icon=":material/science:")

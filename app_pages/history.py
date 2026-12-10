"""Scan history and field analytics page."""

import pandas as pd
import streamlit as st

from utils.shared import delete_scan, get_all_scans, get_stats

st.caption("Diagnostic scans recorded locally in SQLite.")

stats = get_stats()
c1, c2, c3 = st.columns(3, gap="medium")
c1.metric("Total scans", stats["total_scans"], border=True)
c2.metric("Healthy leaves", stats["healthy_scans"], border=True)
c3.metric("Diseases detected", stats["diseased_scans"], border=True)

scans = get_all_scans(limit=50)
if scans:
    history_df = pd.DataFrame(
        [
            {
                "ID": s["id"],
                "Timestamp": s["timestamp"],
                "Crop": s["plant_name"],
                "Diagnosis": s["condition"],
                "Confidence (%)": round(float(s["confidence"]), 1),
                "Status": "Healthy" if s["is_healthy"] else "Infected",
            }
            for s in scans
        ]
    )
    st.dataframe(
        history_df,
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

    with st.container(horizontal=True, vertical_alignment="bottom"):
        del_id = st.number_input(
            "Scan ID to remove",
            min_value=1,
            step=1,
            key="history_delete_id",
        )
        if st.button("Delete record", icon=":material/delete:", key="history_delete_btn"):
            if delete_scan(int(del_id)):
                st.toast(f"Deleted scan #{int(del_id)}", icon=":material/check:")
                st.rerun()
            else:
                st.error("Scan ID not found.")
else:
    st.info("No past scans recorded yet. Run a diagnosis to start building history.", icon=":material/history:")

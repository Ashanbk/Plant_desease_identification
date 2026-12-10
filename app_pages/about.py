"""Project details and academic attribution page."""

import streamlit as st

st.caption("System architecture, dataset background, and academic references.")

with st.container(border=True):
    st.subheader("Project overview", icon=":material/school:")
    st.markdown(
        """
- **Title:** Plant Disease Identification Using Deep Learning and Web-Based Image Classification
- **Institution:** T John Institute of Technology (Academic Year 2026–2027)
- **Department:** Computer Science & Engineering / Information Technology
- **Model architecture:** MobileNetV2 with ImageNet transfer learning
- **Dataset:** PlantVillage open dataset (20,639 leaf images across 15 classes)
- **Tech stack:** Python, PyTorch, Streamlit, FastAPI, SQLite
"""
    )

with st.container(border=True):
    st.subheader("References", icon=":material/menu_book:")
    st.markdown(
        """
1. Hughes, D. P., & Salathé, M. (2015). *An open access repository of images on plant health to enable the development of mobile disease diagnostics.* arXiv:1511.08060.
2. Mohanty, S. P., Hughes, D. P., & Salathé, M. (2016). *Using Deep Learning for Image-Based Plant Disease Detection.* Frontiers in Plant Science, 7, 1419.
3. Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L.-C. (2018). *MobileNetV2: Inverted Residuals and Linear Bottlenecks.* IEEE CVPR, 4510–4520.
"""
    )

st.warning(
    "This prototype is designed for educational screening and preliminary plant-disease "
    "guidance. Consult qualified agricultural extension specialists before making "
    "commercial pesticide or crop-management decisions.",
    title="Educational screening notice",
    icon=":material/info:",
)

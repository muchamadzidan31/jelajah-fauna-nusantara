import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="Tes Kamera MindAR",
    page_icon="📷",
    layout="wide"
)

st.title("📷 Tes Kamera MindAR")

html_file = Path("static/webar/tes_mindar.html")

if html_file.exists():

    st.success("File HTML berhasil ditemukan.")

    st.iframe(
        html_file,
        height=700
    )

else:
    st.error("File tes_mindar.html tidak ditemukan.")
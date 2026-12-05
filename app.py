
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="Tes MindAR",
    page_icon="🦏",
    layout="wide"
)

st.title("🦏 Pengujian Marker Jelajah Fauna Nusantara")

html_file = Path("static/webar/tes_mindar.html")

if html_file.exists():
    st.success("File pengujian ditemukan.")
    st.iframe(html_file, height=750)
else:
    st.error("File tes_mindar.html tidak ditemukan.")
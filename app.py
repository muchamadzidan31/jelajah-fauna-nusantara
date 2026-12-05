import streamlit as st

st.set_page_config(
    page_title="Tes Marker MindAR",
    page_icon="🦏",
    layout="wide"
)

st.title("🦏 Pengujian Marker Jelajah Fauna Nusantara")

st.info("Halaman ini digunakan untuk menguji tiga marker fauna.")

st.iframe(
    "/app/static/webar/tes_mindar.html",
    height=850,
    scrolling=True
)
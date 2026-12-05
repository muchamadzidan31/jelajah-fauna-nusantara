import streamlit as st

st.set_page_config(
    page_title="Tes Marker MindAR",
    page_icon="🦏",
    layout="centered"
)

st.title("🦏 Pengujian Marker Jelajah Fauna Nusantara")

st.write(
    "Pengujian ini digunakan untuk memeriksa apakah "
    "marker Komodo, Orangutan, dan Badak Jawa dapat "
    "dikenali oleh MindAR."
)

st.info(
    "Halaman pengujian WebAR akan dibuka di tab browser baru. "
    "Izinkan akses kamera ketika diminta."
)

AR_URL = "/app/static/webar/tes_mindar.html"

st.link_button(
    "BUKA PENGUJIAN AR SCANNER",
    AR_URL,
    type="primary",
    use_container_width=True
)

st.caption(
    "Pastikan browser menggunakan koneksi HTTPS dan kamera tersedia."
)
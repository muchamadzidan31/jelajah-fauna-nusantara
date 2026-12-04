import streamlit as st
from pathlib import Path

st.title("📷 Tes MindAR - Badak Jawa")

html_file = Path("static/webar/tes_mindar.html")

if html_file.exists():

    st.success("File HTML ditemukan.")

    st.iframe(
        html_file,
        height=700
    )

else:

    st.error("File tes_mindar.html tidak ditemukan.")
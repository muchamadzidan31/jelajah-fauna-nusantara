import streamlit as st
import streamlit.components.v1 as components
import os
from data.fauna import fauna

# =====================================================
# 1. KONFIGURASI APLIKASI
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ICON_PATH = os.path.join(
    BASE_DIR, "static", "images", "icon.png"
)

st.set_page_config(
    page_title="Jelajah Fauna Nusantara",
    page_icon=ICON_PATH if os.path.exists(ICON_PATH) else "🐾",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 2. FUNGSI PENDUKUNG
# =====================================================

def get_image(path):
    """Mengambil lokasi gambar berdasarkan folder proyek."""
    if not path:
        return None

    full_path = os.path.join(BASE_DIR, path)

    if os.path.exists(full_path):
        return full_path

    return None


def show_animal_image(path, caption=None):
    """Menampilkan gambar hewan jika file tersedia."""
    image_path = get_image(path)

    if image_path:
        st.image(
            image_path,
            caption=caption,
            use_container_width=True
        )
    else:
        st.info("Gambar belum tersedia.")


def show_animal_3d(hewan, height=420):
    """Menampilkan model 3D fauna menggunakan komponen model-viewer."""

    nama = hewan.get("nama", "").lower()

    # Lokasi model 3D di dalam folder static/models.
    model_files = {
        "komodo": "komodo.glb",
        "orangutan": "orangutan.glb",
        "badak jawa": "badak-jawa.glb"
    }

    model_file = next(
        (filename for key, filename in model_files.items() if key in nama),
        None
    )

    if not model_file:
        st.info("Model 3D untuk hewan ini belum tersedia.")
        return

    model_path = os.path.join(BASE_DIR, "static", "models", model_file)

    if not os.path.exists(model_path):
        st.warning(
            f"File model 3D belum ditemukan: `static/models/{model_file}`. "
            "Pastikan file GLB tersedia di folder tersebut."
        )
        return

    # URL static Streamlit. URL ini juga digunakan oleh halaman AR proyek.
    model_url = f"/app/static/models/{model_file}"

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <script type="module"
            src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js">
        </script>
        <style>
            html, body {{
                margin: 0;
                padding: 0;
                width: 100%;
                height: 100%;
                overflow: hidden;
                background: #f5faf6;
                font-family: Arial, sans-serif;
            }}
            model-viewer {{
                width: 100%;
                height: 100%;
                min-height: 300px;
                background: #f5faf6;
                --poster-color: #f5faf6;
            }}
            .hint {{
                position: absolute;
                left: 0;
                right: 0;
                bottom: 8px;
                text-align: center;
                color: #557260;
                font-size: 12px;
                pointer-events: none;
            }}
        </style>
    </head>
    <body>
        <model-viewer
            src="{model_url}"
            alt="Model 3D {hewan.get('nama', 'fauna')}"
            camera-controls
            auto-rotate
            rotation-per-second="20deg"
            shadow-intensity="1"
            exposure="1"
            environment-image="neutral"
            interaction-prompt="auto"
            loading="eager">
        </model-viewer>
        <div class="hint">Geser untuk memutar • Scroll/cubit untuk memperbesar</div>
    </body>
    </html>
    """

    components.html(html, height=height, scrolling=False)


def render_animal_card(hewan):
    """Menampilkan kartu informasi hewan."""

    with st.container(border=True):

        show_animal_image(hewan.get("gambar"))

        st.markdown(
            f"### {hewan['nama']}"
        )

        st.caption(
            hewan["ilmiah"]
        )

        st.write(
            hewan["deskripsi"]
        )

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.caption("ASAL")
            st.write(hewan["asal"])

        with col2:
            st.caption("STATUS")
            st.write(hewan["status"])

        with st.expander("🧊 Lihat Tampilan 3D"):
            show_animal_3d(hewan, height=360)


# =====================================================
# 3. CUSTOM CSS
# =====================================================

st.markdown(
    """
    <style>

    /* ==============================
       GLOBAL
    ============================== */

    .stApp {
        background-color: #f7faf7;
    }

    .block-container {
        padding-top: 3rem;
        padding-bottom: 3rem;
        max-width: 1250px;
    }

    h1, h2, h3 {
        color: #173f2a;
    }

    p {
        color: #455b4c;
    }

    /* ==============================
       SIDEBAR
    ============================== */

    [data-testid="stSidebar"] {
        background-color: #153d2b;
    }

    [data-testid="stSidebar"] * {
        color: #ffffff;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        background-color: transparent;
        border-radius: 10px;
        padding: 7px 10px;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background-color: #28583f;
    }

    [data-testid="stSidebar"] hr {
        border-color: #456d55;
    }

    /* ==============================
       HERO SECTION
    ============================== */

    .hero {
        background: linear-gradient(120deg, #153d2b, #28734b);
        padding: 35px;
        border-radius: 20px;
        color: white;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: white;
        font-size: 36px;
        margin-bottom: 10px;
    }

    .hero p {
        color: #e2f1e6;
        font-size: 16px;
        margin-bottom: 0;
    }

    .hero-label {
        color: #bde5c9;
        font-size: 13px;
        font-weight: bold;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    /* ==============================
       SECTION
    ============================== */

    .section-label {
        color: #328052;
        font-size: 13px;
        font-weight: bold;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 5px;
    }

    .section-description {
        color: #718078;
        margin-top: -10px;
        margin-bottom: 20px;
    }

    /* ==============================
       CARD
    ============================== */

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 15px;
        border-color: #e0e9e1;
        background-color: #ffffff;
    }

    [data-testid="stImage"] img {
        border-radius: 10px;
    }

    /* ==============================
       BUTTON
    ============================== */

    .stButton button,
    .stLinkButton a {
        border-radius: 10px;
        font-weight: 600;
    }

    .stButton button[kind="primary"] {
        background-color: #28734b;
        border-color: #28734b;
    }

    .stButton button[kind="primary"]:hover {
        background-color: #1d5938;
        border-color: #1d5938;
    }

    /* ==============================
       METRIC
    ============================== */

    [data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #e0e9e1;
        border-radius: 14px;
        padding: 18px;
    }

    /* ==============================
       EXPANDER
    ============================== */

    [data-testid="stExpander"] {
        border-radius: 12px;
        border-color: #e0e9e1;
        background-color: white;
    }

    /* ==============================
       FOOTER
    ============================== */

    .footer {
        text-align: center;
        color: #829087;
        font-size: 13px;
        padding: 20px 0;
    }

    /* ==============================
       TOMBOL UTAMA
    ============================== */

    /* Tombol Buka AR Scanner dan Periksa Jawaban */
    .stLinkButton a,
    .stFormSubmitButton button {
        background-color: #28734b !important;
        color: #ffffff !important;
        border: 1px solid #28734b !important;
        border-radius: 10px;
        font-weight: 700 !important;
    }

    /* Warna teks di dalam tombol */
    .stLinkButton a *,
    .stFormSubmitButton button * {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Efek ketika mouse diarahkan ke tombol */
    .stLinkButton a:hover,
    .stFormSubmitButton button:hover {
        background-color: #174d30 !important;
        border-color: #174d30 !important;
        color: #ffffff !important;
    }

    /* Efek ketika tombol ditekan */
    .stLinkButton a:active,
    .stFormSubmitButton button:active {
        background-color: #123d26 !important;
        color: #ffffff !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 4. SIDEBAR
# =====================================================

with st.sidebar:

    if os.path.exists(ICON_PATH):

        col1, col2, col3 = st.columns([1, 2, 1])

        with col2:
            st.image(
                ICON_PATH,
                width=130
            )

    else:
        st.markdown("# 🐾")

    st.markdown(
        """
        <h2 style="color:white; margin-bottom:0; text-align:center; margin-left:-10px;">
            Jelajah Fauna Nusantara
        </h2>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("### MENU UTAMA")

    menu = st.radio(
        "Navigasi",
        [
            "Beranda",
            "Katalog Fauna",
            "Detail Fauna",
            "AR Scanner",
            "Edukasi Konservasi",
            "Kuis"
        ],
        format_func=lambda x: {
            "Beranda": "🏠  Beranda",
            "Katalog Fauna": "🐾  Katalog Fauna",
            "Detail Fauna": "🔎  Detail Fauna",
            "AR Scanner": "📷  AR Scanner",
            "Edukasi Konservasi": "🌳  Edukasi Konservasi",
            "Kuis": "📝  Kuis Pengetahuan"
        }[x],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        """
        <div style="font-size:12px; color:#c8dfce;">
            <b>JELAJAH FAUNA NUSANTARA</b><br>
            Media Edukasi Extended Reality
            <br><br>
            Mengenal, menjaga, dan melestarikan
            kekayaan fauna Indonesia.
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# 5. HEADER UTAMA
# =====================================================

col_logo, col_header = st.columns(
    [0.12, 0.88],
    vertical_alignment="center"
)

with col_logo:
    # Memberikan jarak dari top bar Streamlit
    st.markdown(
        "<div style='height: 15px;'></div>",
        unsafe_allow_html=True
    )

    if os.path.exists(ICON_PATH):
        st.image(ICON_PATH, width=100)
    else:
        st.markdown("# 🐾")

with col_header:
    st.markdown(
        """
        <div>
            <h2 style="margin-bottom:0;">
                Jelajah Fauna Nusantara
            </h2>
            <p style="margin-top:0; color:#718078;">
                Mengenal dan Melestarikan Hewan Langka Indonesia
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()


# =====================================================
# 6. BERANDA
# =====================================================

if menu == "Beranda":

    st.html("""
        <div class="hero">
            <div class="hero-label">
                EXPLORING INDONESIAN WILDLIFE
            </div>

            <h1>
                Kenali Fauna,<br>
                Lestarikan Nusantara! 🌿
            </h1>

            <p>
                Jelajahi keunikan hewan langka Indonesia
                melalui informasi edukatif dan pengalaman
                Augmented Reality yang interaktif.
            </p>
        </div>
        """)

    st.markdown(
        '<div class="section-label">RINGKASAN APLIKASI</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "🐾 Koleksi Fauna",
            f"{len(fauna)} Hewan"
        )

    with col2:
        st.metric(
            "📚 Menu Aplikasi",
            "6 Menu"
        )

    with col3:
        st.metric(
            "🌐 Teknologi",
            "Web-Based XR"
        )

    st.write("")

    st.markdown(
        "## 🌱 Selamat Datang!"
    )

    st.write(
        """
        Indonesia memiliki kekayaan keanekaragaman hayati
        yang perlu dijaga bersama. Melalui aplikasi ini,
        kamu dapat mengenal berbagai hewan langka,
        mempelajari habitatnya, memahami ancamannya,
        dan mengetahui upaya pelestariannya.
        """
    )

    st.markdown("## 🐾 Jelajahi Fauna Indonesia")

    st.markdown(
        '<p class="section-description">'
        'Kenali beberapa hewan langka yang menjadi bagian '
        'dari kekayaan alam Indonesia.'
        '</p>',
        unsafe_allow_html=True
    )

    cols = st.columns(3)

    for i, hewan in enumerate(fauna):

        with cols[i % 3]:
            render_animal_card(hewan)

    st.write("")

    st.markdown("## ✨ Fitur Aplikasi")

    fitur = [
        (
            "📚",
            "Katalog Fauna",
            "Melihat koleksi hewan langka Indonesia."
        ),
        (
            "🔎",
            "Detail Fauna",
            "Mempelajari informasi lengkap setiap hewan."
        ),
        (
            "📷",
            "AR Scanner",
            "Memindai kartu dan melihat model hewan 3D."
        ),
        (
            "🌳",
            "Edukasi Konservasi",
            "Mengenal ancaman dan upaya pelestarian."
        ),
        (
            "📝",
            "Kuis Pengetahuan",
            "Menguji pengetahuan tentang fauna Indonesia."
        ),
        (
            "🌐",
            "Berbasis Web",
            "Dapat diakses melalui browser laptop dan HP."
        )
    ]

    feature_cols = st.columns(3)

    for i, (icon, title, description) in enumerate(fitur):

        with feature_cols[i % 3]:

            with st.container(border=True):
                st.markdown(f"## {icon}")
                st.markdown(f"**{title}**")
                st.caption(description)


# =====================================================
# 7. KATALOG FAUNA
# =====================================================

elif menu == "Katalog Fauna":

    st.markdown("## 📚 Katalog Hewan Langka")

    st.markdown(
        """
        Temukan berbagai informasi mengenai hewan langka
        yang menjadi kekayaan alam Indonesia.
        """
    )

    st.divider()

    cols = st.columns(3)

    for i, hewan in enumerate(fauna):

        with cols[i % 3]:
            render_animal_card(hewan)


# =====================================================
# 8. DETAIL FAUNA
# =====================================================

elif menu == "Detail Fauna":

    st.markdown("## 🔎 Detail Fauna")

    st.write(
        "Pilih salah satu hewan untuk melihat informasi lengkap."
    )

    pilihan = st.selectbox(
        "Pilih hewan",
        [h["nama"] for h in fauna]
    )

    hewan = next(
        h for h in fauna if h["nama"] == pilihan
    )

    st.write("")

    col1, col2 = st.columns([1, 1.2])

    with col1:
        show_animal_image(
            hewan.get("gambar"),
            hewan["nama"]
        )

        st.markdown("### 🧊 Tampilan 3D")
        show_animal_3d(hewan, height=480)

    with col2:

        st.markdown(
            f"## {hewan['nama']}"
        )

        st.caption(
            hewan["ilmiah"]
        )

        st.divider()

        st.markdown("**📍 Asal**")
        st.write(hewan["asal"])

        st.markdown("**🌿 Habitat**")
        st.write(hewan["habitat"])

        st.markdown("**🍃 Makanan**")
        st.write(hewan["makanan"])

        st.markdown("**🛡️ Status Konservasi**")
        st.info(hewan["status"])

    st.divider()

    st.markdown("### 📖 Deskripsi")
    st.write(hewan["deskripsi"])

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            st.markdown("### ⚠️ Ancaman")
            st.write(hewan["ancaman"])

    with col2:

        with st.container(border=True):

            st.markdown("### 🌳 Upaya Pelestarian")
            st.write(hewan["konservasi"])


# =====================================================
# 9. AR SCANNER
# =====================================================

elif menu == "AR Scanner":

    st.markdown("## 📷 Augmented Reality Scanner")

    st.markdown(
        """
        Lihat pengalaman pengenalan hewan dalam bentuk
        objek 3D melalui teknologi Augmented Reality.
        """
    )

    st.write("")

    with st.container(border=True):

        col1, col2 = st.columns([1.2, 1])

        with col1:

            st.markdown("### 🚀 Mulai Pengalaman AR")

            st.write(
                """
                Arahkan kamera perangkat ke kartu edukasi
                hewan untuk menampilkan model 3D.

                Kartu yang dapat dipindai:
                """
            )

            st.markdown(
                """
                - 🦎 Komodo
                - 🦧 Orangutan
                - 🦏 Badak Jawa
                """
            )

            ar_url = "/app/static/webar/ar.html"

            st.link_button(
                "🚀 Buka AR Scanner",
                ar_url,
                type="primary",
                use_container_width=True
            )

        with col2:

            st.markdown(
                """
                <div style="
                    background:#eaf5ed;
                    padding:25px;
                    border-radius:15px;
                    text-align:center;
                ">
                    <div style="font-size:75px;">📷</div>
                    <h3 style="color:#205c39;">
                        Scan & Explore
                    </h3>
                    <p>
                        Pindai kartu edukasi dan
                        kenali fauna Indonesia
                        dalam bentuk 3D.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")

    st.warning(
        """
        **Petunjuk penggunaan:**

        1. Siapkan kartu marker Komodo, Orangutan, atau Badak Jawa.
        2. Tekan tombol Buka AR Scanner.
        3. Izinkan akses kamera pada browser.
        4. Arahkan kamera ke kartu marker.
        5. Tunggu hingga objek 3D muncul.
        """
    )

    st.info(
        "Pastikan halaman AR dibuka melalui HTTPS ketika "
        "aplikasi sudah dihosting, agar kamera dapat digunakan."
    )


# =====================================================
# 10. EDUKASI KONSERVASI
# =====================================================

elif menu == "Edukasi Konservasi":

    st.markdown("## 🌳 Edukasi Konservasi")

    st.markdown(
        """
        Pelestarian satwa merupakan tanggung jawab bersama.
        Dengan memahami ancaman yang dihadapi hewan,
        kita dapat ikut menjaga kelestarian keanekaragaman
        hayati Indonesia.
        """
    )

    st.divider()

    st.markdown("### 🐾 Kenali Ancaman dan Upaya Pelestarian")

    for hewan in fauna:

        with st.expander(
            f"🌿 Pelestarian {hewan['nama']}"
        ):

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### ⚠️ Ancaman")
                st.write(hewan["ancaman"])

            with col2:
                st.markdown("#### 🌳 Upaya Pelestarian")
                st.write(hewan["konservasi"])


# =====================================================
# 11. KUIS
# =====================================================

elif menu == "Kuis":

    st.markdown("## 📝 Kuis Pengetahuan Fauna")

    st.write(
        """
        Seberapa jauh pengetahuanmu tentang hewan langka
        Indonesia? Jawab pertanyaan berikut untuk menguji
        pemahamanmu.
        """
    )

    pertanyaan = [
        {
            "soal": "Di mana habitat utama Badak Jawa saat ini?",
            "opsi": [
                "Kalimantan",
                "Ujung Kulon",
                "Sulawesi",
                "Papua"
            ],
            "jawaban": "Ujung Kulon"
        },
        {
            "soal": "Apa nama ilmiah Komodo?",
            "opsi": [
                "Pongo spp.",
                "Varanus komodoensis",
                "Rhinoceros sondaicus",
                "Panthera tigris"
            ],
            "jawaban": "Varanus komodoensis"
        },
        {
            "soal": "Apa ancaman utama bagi Orangutan?",
            "opsi": [
                "Kerusakan hutan",
                "Salju",
                "Gunung es",
                "Kekurangan air laut"
            ],
            "jawaban": "Kerusakan hutan"
        }
    ]

    st.markdown(
        f"""
        <div style="
            background:#eaf5ed;
            padding:15px 20px;
            border-radius:12px;
            margin-bottom:20px;
        ">
            <b>📌 Petunjuk Kuis</b><br>
            Jumlah pertanyaan: {len(pertanyaan)} soal<br>
            Pilih satu jawaban yang paling tepat untuk setiap soal.
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.form("form_kuis"):

        jawaban_user = []

        for i, soal in enumerate(pertanyaan):

            with st.container(border=True):

                st.markdown(
                    f"**Pertanyaan {i + 1}**"
                )

                st.write(soal["soal"])

                jawaban = st.radio(
                    "Pilih jawaban:",
                    soal["opsi"],
                    key=f"soal_{i}"
                )

                jawaban_user.append(jawaban)

        submit = st.form_submit_button(
            "✅ Periksa Jawaban",
            type="primary",
            use_container_width=True
        )

    if submit:

        skor = 0

        for i, soal in enumerate(pertanyaan):

            if jawaban_user[i] == soal["jawaban"]:
                skor += 1

        nilai = int(
            (skor / len(pertanyaan)) * 100
        )

        st.divider()

        st.markdown("## 🎉 Hasil Kuis")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Nilai Kamu",
                f"{nilai}/100"
            )

        with col2:
            st.metric(
                "Jawaban Benar",
                f"{skor}/{len(pertanyaan)}"
            )

        if nilai == 100:

            st.success(
                "Luar biasa! Semua jawaban kamu benar. 🌟"
            )

        elif nilai >= 60:

            st.info(
                "Bagus! Kamu sudah cukup mengenal fauna Indonesia. 👏"
            )

        else:

            st.warning(
                "Tetap semangat! Pelajari kembali materi fauna "
                "dan coba lagi. 💪"
            )

        with st.expander("📖 Lihat Pembahasan Jawaban"):

            for i, soal in enumerate(pertanyaan):

                benar = (
                    jawaban_user[i] == soal["jawaban"]
                )

                if benar:
                    st.success(
                        f"{i + 1}. Benar — {soal['jawaban']}"
                    )
                else:
                    st.error(
                        f"{i + 1}. Jawaban benar: {soal['jawaban']}"
                    )


# =====================================================
# 12. FOOTER
# =====================================================

st.divider()

st.markdown(
    """
    <div class="footer">
        <b>🐾 Jelajah Fauna Nusantara</b><br>
        Media Edukasi Extended Reality<br>
        Mengenal, Menjaga, dan Melestarikan Fauna Indonesia.
        <br><br>
        © 2026 Jelajah Fauna Nusantara
    </div>
    """,
    unsafe_allow_html=True
)
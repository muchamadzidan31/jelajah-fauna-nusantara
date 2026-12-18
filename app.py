import base64
import os
import streamlit as st
import streamlit.components.v1 as components
from data.fauna import fauna

# =====================================================
# 1. KONFIGURASI APLIKASI
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ICON_PATH = os.path.join(
    BASE_DIR, "static", "images", "icon.png"
)

# Isi WEBAR_EXTERNAL_URL (via environment variable atau langsung di sini)
# dengan URL HTTPS WebAR terpisah (misalnya GitHub Pages) jika sudah tersedia.
# Jika masih kosong atau mengarah ke halaman utama Streamlit, tombol akan membuka
# AR Scanner langsung di halaman ini tanpa kembali ke halaman awal.
WEBAR_EXTERNAL_URL = os.getenv("WEBAR_EXTERNAL_URL", "").strip()

st.set_page_config(
    page_title="Jelajah Fauna Nusantara",
    page_icon=ICON_PATH if os.path.exists(ICON_PATH) else "🐾",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "active_3d_animal" not in st.session_state:
    st.session_state.active_3d_animal = None

if "show_ar_scanner" not in st.session_state:
    st.session_state.show_ar_scanner = False

if "ar_target_choice" not in st.session_state:
    st.session_state.ar_target_choice = "Auto (MindAR)"

if "ar_scan_mode" not in st.session_state:
    st.session_state.ar_scan_mode = "Deteksi Otomatis (MindAR)"

if "ar_auto_sim_delay" not in st.session_state:
    st.session_state.ar_auto_sim_delay = 2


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


def get_animal_3d_model_path(hewan):
    """Mengambil path file .glb berdasarkan nama hewan jika tersedia."""
    nama = hewan.get("nama", "").lower()

    model_files = {
        "komodo": "komodo4.glb",
        "orangutan": "orangutan.glb",
        "badak jawa": "badak-jawa.glb"
    }

    model_file = next(
        (filename for key, filename in model_files.items() if key in nama),
        None
    )

    if not model_file:
        return None

    model_path = os.path.join(BASE_DIR, "static", "models", model_file)

    if not os.path.exists(model_path):
        return None

    return model_path


@st.cache_data(show_spinner=False)
def encode_file_base64(file_path):
    """Mengubah file biner (.glb / .mind) menjadi string base64 dengan cache."""
    if not file_path or not os.path.exists(file_path):
        return None
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def render_3d_viewer(model_path, title="Model 3D", height=430):
    """Menampilkan model .glb langsung di dalam aplikasi menggunakan <model-viewer>."""
    b64_glb = encode_file_base64(model_path)

    viewer_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8" />
        <script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/3.5.0/model-viewer.min.js"></script>
        <style>
            body {{
                margin: 0;
                background: #f7faf7;
                font-family: sans-serif;
            }}
            model-viewer {{
                width: 100%;
                height: {height}px;
                border-radius: 14px;
                background-color: #eaf5ed;
            }}
        </style>
    </head>
    <body>
        <model-viewer
            src="data:model/gltf-binary;base64,{b64_glb}"
            alt="{title}"
            camera-controls
            auto-rotate
            shadow-intensity="1">
        </model-viewer>
    </body>
    </html>
    """
    components.html(viewer_html, height=height + 16)


def show_active_3d_viewer(context_key):
    """Menampilkan panel model 3D jika tombol Lihat Tampilan 3D diklik."""
    hewan_aktif = st.session_state.active_3d_animal
    if not hewan_aktif:
        return

    model_path = get_animal_3d_model_path(hewan_aktif)
    if not model_path:
        return

    st.write("")
    with st.container(border=True):
        col_judul, col_tutup = st.columns([0.82, 0.18], vertical_alignment="center")

        with col_judul:
            st.markdown(f"### 🧊 Tampilan 3D: {hewan_aktif['nama']}")
            st.caption("Seret untuk memutar • Scroll/cubit untuk zoom • Klik kanan untuk menggeser")

        with col_tutup:
            if st.button("✖ Tutup", key=f"tutup_3d_{context_key}", use_container_width=True):
                st.session_state.active_3d_animal = None
                st.rerun()

        render_3d_viewer(model_path, title=hewan_aktif["nama"], height=430)


def show_3d_button(hewan, key_suffix):
    """Menampilkan tombol 3D selebar card hewan dan langsung membuka tampilan 3D hewan."""
    model_path = get_animal_3d_model_path(hewan)

    if model_path:
        if st.button(
            "🧊 Lihat Tampilan 3D",
            key=f"lihat_3d_{key_suffix}",
            use_container_width=True
        ):
            st.session_state.active_3d_animal = hewan
            st.rerun()
    else:
        st.button(
            "🧊 Model 3D Belum Tersedia",
            key=f"model_3d_unavailable_{key_suffix}",
            disabled=True,
            use_container_width=True
        )


def render_animal_card(hewan, index=0):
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

        show_3d_button(hewan, f"card_{hewan['nama']}_{index}")


def render_embedded_ar_scanner(
    selected_target="Auto (MindAR)",
    scan_mode="Deteksi Otomatis (MindAR)",
    auto_sim_delay=2
):
    """Merender WebAR MindAR di dalam halaman AR Scanner dengan opsi target & simulasi."""
    targets_path = os.path.join(BASE_DIR, "static", "markers", "targets.mind")
    komodo_path = os.path.join(BASE_DIR, "static", "models", "komodo4.glb")
    orangutan_path = os.path.join(BASE_DIR, "static", "models", "orangutan.glb")
    badak_path = os.path.join(BASE_DIR, "static", "models", "badak-jawa.glb")

    if not os.path.exists(targets_path):
        st.error(
            "File marker `static/markers/targets.mind` tidak ditemukan di repository."
        )
        return

    b64_targets = encode_file_base64(targets_path)
    b64_komodo = encode_file_base64(komodo_path)
    b64_orangutan = encode_file_base64(orangutan_path)
    b64_badak = encode_file_base64(badak_path)

    target_index_map = {
        "Auto (MindAR)": -1,
        "Komodo": 0,
        "Orangutan": 1,
        "Badak Jawa": 2
    }
    forced_index = target_index_map.get(selected_target, -1)
    is_sim_mode = "Simulasi" in scan_mode
    sim_delay_ms = max(0, int(auto_sim_delay)) * 1000

    ar_html = f"""
    <!DOCTYPE html>
    <html lang="id">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
        <script src="https://aframe.io/releases/1.5.0/aframe.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/mind-ar@1.2.5/dist/mindar-image-aframe.prod.js"></script>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            html, body {{
                width: 100%;
                height: 100%;
                overflow: hidden;
                font-family: Arial, sans-serif;
                background: #101820;
                border-radius: 14px;
            }}
            #ar-wrapper {{
                position: relative;
                width: 100%;
                height: 100%;
                overflow: hidden;
                background: radial-gradient(circle at 50% 35%, #1d352a 0%, #101820 75%);
            }}
            #virtual-stage {{
                position: absolute;
                inset: 0;
                z-index: 0;
                display: none;
                align-items: center;
                justify-content: center;
                background:
                    linear-gradient(rgba(255,255,255,0.04) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(255,255,255,0.04) 1px, transparent 1px),
                    radial-gradient(circle at 50% 45%, #234937 0%, #0e161d 80%);
                background-size: 32px 32px, 32px 32px, 100% 100%;
            }}
            #virtual-stage.active {{
                display: flex;
            }}
            #virtual-stage-note {{
                position: absolute;
                bottom: 12px;
                right: 14px;
                padding: 5px 10px;
                border-radius: 8px;
                font-size: 11px;
                color: #d8efe0;
                background: rgba(0, 0, 0, 0.55);
                border: 1px solid rgba(255, 255, 255, 0.16);
            }}
            #ar-scene, a-scene, #ar-scene canvas, a-scene canvas {{
                position: absolute !important;
                top: 0 !important;
                left: 0 !important;
                width: 100% !important;
                height: 100% !important;
                z-index: 2 !important;
            }}
            #ar-scene video, a-scene video, video {{
                position: absolute !important;
                top: 0 !important;
                left: 0 !important;
                width: 100% !important;
                height: 100% !important;
                object-fit: cover !important;
                z-index: 1 !important;
            }}
            .a-enter-vr, .a-enter-ar, .a-orientation-modal {{
                display: none !important;
            }}
            #control-panel {{
                position: absolute;
                top: 12px;
                left: 12px;
                z-index: 20;
                width: 295px;
                max-width: calc(100% - 24px);
                padding: 14px;
                color: white;
                background: rgba(0, 0, 0, 0.82);
                border-radius: 12px;
            }}
            #control-panel h2 {{
                font-size: 16px;
                margin-bottom: 6px;
            }}
            #mode-caption {{
                font-size: 11px;
                color: #ffd166;
                margin-bottom: 8px;
            }}
            #status {{
                font-size: 13px;
                line-height: 1.45;
                color: #a9e8bd;
                margin-bottom: 10px;
                overflow-wrap: anywhere;
            }}
            #animal-info {{
                border-top: 1px solid #555;
                padding-top: 8px;
            }}
            #animal-name {{
                font-size: 15px;
                margin-bottom: 4px;
            }}
            #animal-description {{
                font-size: 12px;
                line-height: 1.45;
                color: #e2e8e4;
            }}
            .panel-btn {{
                display: block;
                width: 100%;
                margin-top: 10px;
                padding: 9px;
                border: none;
                border-radius: 8px;
                color: white;
                font-size: 13px;
                font-weight: bold;
                cursor: pointer;
            }}
            #start-camera-button {{
                background: #238b57;
            }}
            #start-camera-button:disabled {{
                opacity: 0.55;
                cursor: not-allowed;
            }}
            #sim-scan-button {{
                background: #2b6cb0;
                display: none;
            }}
            #reset-scan-button {{
                background: #4a5568;
                display: none;
            }}
            #live-scan-badge {{
                position: absolute;
                top: 12px;
                right: 12px;
                z-index: 25;
                max-width: 340px;
                padding: 8px 12px;
                border-radius: 999px;
                font-size: 12px;
                font-weight: 700;
                color: #ffffff;
                background: rgba(23, 63, 42, 0.88);
                border: 1px solid rgba(255, 255, 255, 0.25);
                pointer-events: none;
                overflow-wrap: anywhere;
            }}
            #live-scan-badge.status-scanning {{
                background: rgba(31, 78, 121, 0.92);
            }}
            #live-scan-badge.status-success {{
                background: rgba(35, 139, 87, 0.95);
            }}
            #live-scan-badge.status-error {{
                background: rgba(180, 35, 24, 0.95);
            }}
            #sim-overlay-card {{
                position: absolute;
                left: 50%;
                bottom: 18px;
                transform: translateX(-50%);
                z-index: 24;
                width: min(440px, calc(100% - 28px));
                background: rgba(16, 24, 32, 0.92);
                border: 1px solid rgba(169, 232, 189, 0.45);
                border-radius: 14px;
                padding: 12px;
                color: #ffffff;
                display: none;
            }}
            #sim-overlay-header {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 8px;
                font-size: 13px;
                font-weight: 700;
                color: #a9e8bd;
            }}
            #sim-model-viewer {{
                width: 100%;
                height: 230px;
                border-radius: 10px;
                background: #1b2a36;
            }}
        </style>
    </head>
    <body>
        <div id="ar-wrapper">
            <div id="virtual-stage">
                <div id="virtual-stage-note">
                    Mode Fallback Tanpa Kamera (VIDEO_FAIL)
                </div>
            </div>

            <div id="live-scan-badge" class="status-scanning">
                ⏳ Menyiapkan scanner...
            </div>

            <div id="control-panel">
                <h2>🐾 AR Fauna Scanner</h2>
                <div id="mode-caption">
                    Mode: {"Simulasi Scan (Fallback)" if is_sim_mode else "Deteksi Otomatis MindAR"} • Target: {selected_target}
                </div>
                <p id="status">Menyiapkan AR Scanner...</p>
                <div id="animal-info">
                    <h3 id="animal-name">Belum ada hewan terdeteksi</h3>
                    <p id="animal-description">
                        Arahkan kamera ke kartu Komodo, Orangutan, atau Badak Jawa.
                    </p>
                </div>
                <button id="start-camera-button" class="panel-btn" type="button" disabled>
                    Menyiapkan kamera...
                </button>
                <button id="sim-scan-button" class="panel-btn" type="button">
                    🎯 Simulasikan Scan Kartu
                </button>
                <button id="reset-scan-button" class="panel-btn" type="button">
                    🔄 Reset Scan
                </button>
            </div>

            <div id="sim-overlay-card">
                <div id="sim-overlay-header">
                    <span id="sim-overlay-title">Model 3D Terdeteksi</span>
                    <span id="sim-overlay-tag">SIMULASI</span>
                </div>
                <model-viewer
                    id="sim-model-viewer"
                    camera-controls
                    auto-rotate
                    shadow-intensity="1">
                </model-viewer>
            </div>

            <a-scene
                id="ar-scene"
                mindar-image="
                    imageTargetSrc: data:application/octet-stream;base64,{b64_targets};
                    autoStart: false;
                    uiLoading: no;
                    uiError: no;
                    uiScanning: no;
                    maxTrack: 1;
                "
                color-space="sRGB"
                renderer="colorManagement: true; antialias: true; alpha: true;"
                embedded
                vr-mode-ui="enabled: false"
                device-orientation-permission-ui="enabled: false">

                <a-light type="ambient" intensity="1.2"></a-light>
                <a-light type="directional" intensity="1.4" position="1 2 2"></a-light>

                <a-camera position="0 0 0" look-controls="enabled: false"></a-camera>

                <a-entity id="target-komodo" mindar-image-target="targetIndex: 0"></a-entity>
                <a-entity id="target-orangutan" mindar-image-target="targetIndex: 1"></a-entity>
                <a-entity id="target-badak" mindar-image-target="targetIndex: 2"></a-entity>
            </a-scene>
        </div>

        <script type="module">
            import "https://ajax.googleapis.com/ajax/libs/model-viewer/3.5.0/model-viewer.min.js";
        </script>

        <script>
            try {{
                if (window.frameElement) {{
                    window.frameElement.setAttribute(
                        "allow",
                        "camera; microphone; accelerometer; gyroscope; xr-spatial-tracking"
                    );
                }}
            }} catch (e) {{}}

            const animals = {{
                0: {{
                    name: "Komodo",
                    description: "Komodo merupakan kadal terbesar di dunia yang hidup secara alami di Indonesia.",
                    modelData: "{b64_komodo or ''}"
                }},
                1: {{
                    name: "Orangutan",
                    description: "Orangutan merupakan primata yang hidup di hutan Sumatra dan Kalimantan.",
                    modelData: "{b64_orangutan or ''}"
                }},
                2: {{
                    name: "Badak Jawa",
                    description: "Badak Jawa merupakan salah satu spesies badak paling langka di dunia.",
                    modelData: "{b64_badak or ''}"
                }}
            }};

            const FORCED_INDEX = {forced_index};
            const IS_SIM_MODE = {"true" if is_sim_mode else "false"};
            const SIM_DELAY_MS = {sim_delay_ms};

            const scene = document.getElementById("ar-scene");
            const virtualStage = document.getElementById("virtual-stage");
            const statusText = document.getElementById("status");
            const liveBadge = document.getElementById("live-scan-badge");
            const animalName = document.getElementById("animal-name");
            const animalDescription = document.getElementById("animal-description");
            const startButton = document.getElementById("start-camera-button");
            const simScanButton = document.getElementById("sim-scan-button");
            const resetScanButton = document.getElementById("reset-scan-button");
            const simOverlayCard = document.getElementById("sim-overlay-card");
            const simOverlayTitle = document.getElementById("sim-overlay-title");
            const simModelViewer = document.getElementById("sim-model-viewer");
            const targetIds = ["target-komodo", "target-orangutan", "target-badak"];

            let arSystem = null;
            let arReady = false;
            let arStarting = false;
            let arInitialized = false;
            let cameraFallbackActive = false;
            let activeTarget = null;
            let startTimeout = null;
            let videoPollTimer = null;
            let autoSimTimer = null;
            const modelElements = {{}};

            function setStatus(msg, state = "scanning") {{
                statusText.textContent = msg;
                if (!liveBadge) return;

                liveBadge.classList.remove("status-scanning", "status-success", "status-error");
                if (state === "success") {{
                    liveBadge.classList.add("status-success");
                    liveBadge.textContent = "✅ " + msg;
                }} else if (state === "error") {{
                    liveBadge.classList.add("status-error");
                    liveBadge.textContent = "❌ " + msg;
                }} else {{
                    liveBadge.classList.add("status-scanning");
                    liveBadge.textContent = "⏳ " + msg;
                }}
            }}

            function stopCameraWatchers() {{
                if (startTimeout) {{
                    clearTimeout(startTimeout);
                    startTimeout = null;
                }}
                if (videoPollTimer) {{
                    clearInterval(videoPollTimer);
                    videoPollTimer = null;
                }}
                if (autoSimTimer) {{
                    clearTimeout(autoSimTimer);
                    autoSimTimer = null;
                }}
            }}

            function showSimulatedModel(index) {{
                const targetIndex = index >= 0 ? index : 0;
                const animal = animals[targetIndex];
                if (!animal) return;

                activeTarget = targetIndex;
                animalName.textContent = animal.name;
                animalDescription.textContent = animal.description;

                if (animal.modelData) {{
                    simModelViewer.src = "data:model/gltf-binary;base64," + animal.modelData;
                }}
                simOverlayTitle.textContent = "Model 3D: " + animal.name;
                simOverlayCard.style.display = "block";
                resetScanButton.style.display = "block";
                const prefix = cameraFallbackActive ? "FALLBACK TAMPIL" : "SIMULASI BERHASIL";
                setStatus(prefix + ": " + animal.name + " tampil", "success");
            }}

            function hideSimulatedModel() {{
                simOverlayCard.style.display = "none";
                resetScanButton.style.display = "none";
                activeTarget = null;
                animalName.textContent = "Belum ada hewan terdeteksi";
                animalDescription.textContent =
                    "Arahkan kamera ke kartu Komodo, Orangutan, atau Badak Jawa.";
            }}

            function enterNoCameraFallback(reasonText) {{
                stopCameraWatchers();
                arStarting = false;
                cameraFallbackActive = true;
                virtualStage.classList.add("active");
                startButton.style.display = "none";
                simScanButton.style.display = "block";

                const targetLabel = FORCED_INDEX >= 0 ? animals[FORCED_INDEX].name : "Komodo";
                setStatus(
                    "Kamera gagal (" + reasonText + "). Fallback aktif: simulasi " + targetLabel + " dalam " + (SIM_DELAY_MS / 1000) + " dtk...",
                    "scanning"
                );

                autoSimTimer = setTimeout(function () {{
                    showSimulatedModel(FORCED_INDEX >= 0 ? FORCED_INDEX : 0);
                }}, SIM_DELAY_MS);
            }}

            function markCameraActive() {{
                if (arReady) return;
                stopCameraWatchers();
                arReady = true;
                arStarting = false;
                cameraFallbackActive = false;
                virtualStage.classList.remove("active");
                startButton.style.display = "none";

                if (IS_SIM_MODE) {{
                    simScanButton.style.display = "block";
                    const targetLabel = FORCED_INDEX >= 0 ? animals[FORCED_INDEX].name : "Komodo";
                    setStatus(
                        "Kamera aktif. Simulasi scan " + targetLabel + " dalam " + (SIM_DELAY_MS / 1000) + " dtk...",
                        "scanning"
                    );
                    autoSimTimer = setTimeout(function () {{
                        showSimulatedModel(FORCED_INDEX >= 0 ? FORCED_INDEX : 0);
                    }}, SIM_DELAY_MS);
                }} else {{
                    setStatus("SCANNING: Kamera aktif, arahkan ke marker", "scanning");
                }}
            }}

            function loadAnimalModel(index) {{
                const animal = animals[index];
                const target = document.getElementById(targetIds[index]);
                if (!animal || !target || !animal.modelData) return;

                if (modelElements[index]) {{
                    modelElements[index].setAttribute("visible", "true");
                    setStatus("BERHASIL: " + animal.name + " terdeteksi & tampil", "success");
                    return;
                }}

                setStatus("Memuat model 3D " + animal.name + "...", "scanning");

                const model = document.createElement("a-gltf-model");
                modelElements[index] = model;
                model.setAttribute("src", "data:model/gltf-binary;base64," + animal.modelData);
                model.setAttribute("position", "0 0 0.08");
                model.setAttribute("rotation", "0 0 0");
                model.setAttribute("scale", "0.35 0.35 0.35");

                model.addEventListener("model-loaded", function () {{
                    if (activeTarget === index) {{
                        setStatus("BERHASIL: " + animal.name + " terdeteksi & tampil", "success");
                    }}
                }});

                model.addEventListener("model-error", function () {{
                    if (activeTarget === index) {{
                        setStatus("GAGAL memuat model 3D " + animal.name, "error");
                    }}
                }});

                target.appendChild(model);
            }}

            function initializeAR() {{
                if (arInitialized) return;
                if (!scene || !scene.systems || !scene.systems["mindar-image-system"]) return;

                arSystem = scene.systems["mindar-image-system"];
                arInitialized = true;

                targetIds.forEach(function (id, index) {{
                    const target = document.getElementById(id);
                    if (!target) return;

                    target.addEventListener("targetFound", function () {{
                        if (FORCED_INDEX >= 0 && index !== FORCED_INDEX) return;
                        stopCameraWatchers();
                        arReady = true;
                        arStarting = false;
                        startButton.style.display = "none";
                        activeTarget = index;
                        animalName.textContent = animals[index].name;
                        animalDescription.textContent = animals[index].description;
                        setStatus("BERHASIL: Marker " + animals[index].name + " terbaca", "success");
                        loadAnimalModel(index);
                    }});

                    target.addEventListener("targetLost", function () {{
                        if (modelElements[index]) {{
                            modelElements[index].setAttribute("visible", "false");
                        }}
                        if (activeTarget === index && !IS_SIM_MODE && !cameraFallbackActive) {{
                            activeTarget = null;
                            animalName.textContent = "Belum ada hewan terdeteksi";
                            animalDescription.textContent =
                                "Arahkan kamera ke kartu Komodo, Orangutan, atau Badak Jawa.";
                            setStatus("SCANNING: Cari kartu marker...", "scanning");
                        }}
                    }});
                }});

                startButton.disabled = false;
                startButton.textContent = IS_SIM_MODE ? "📷 Mulai Kamera / Simulasi" : "📷 Mulai Kamera";
                setStatus(
                    IS_SIM_MODE
                        ? "Scanner siap. Tekan tombol untuk mulai (otomatis fallback jika kamera gagal)."
                        : "Scanner siap. Tekan tombol Mulai Kamera.",
                    "scanning"
                );
            }}

            simScanButton.addEventListener("click", function () {{
                if (autoSimTimer) {{
                    clearTimeout(autoSimTimer);
                    autoSimTimer = null;
                }}
                showSimulatedModel(FORCED_INDEX >= 0 ? FORCED_INDEX : 0);
            }});

            resetScanButton.addEventListener("click", function () {{
                hideSimulatedModel();
                if (cameraFallbackActive) {{
                    setStatus("Fallback aktif. Tekan Simulasikan Scan Kartu.", "scanning");
                }} else {{
                    setStatus("SCANNING: Kamera aktif, arahkan ke marker", "scanning");
                }}
            }});

            scene.addEventListener("arReady", function () {{
                markCameraActive();
            }});

            scene.addEventListener("arError", function (event) {{
                const detail = event && event.detail ? JSON.stringify(event.detail) : "VIDEO_FAIL";
                if (IS_SIM_MODE) {{
                    enterNoCameraFallback(detail);
                    return;
                }}
                stopCameraWatchers();
                arStarting = false;
                startButton.disabled = false;
                startButton.textContent = "Coba Lagi";
                setStatus("GAGAL buka kamera: " + detail, "error");
            }});

            startButton.addEventListener("click", async function () {{
                if (arStarting || arReady || cameraFallbackActive) return;
                arStarting = true;
                startButton.disabled = true;
                startButton.textContent = "Mengaktifkan Kamera...";
                setStatus("Meminta izin kamera...", "scanning");

                stopCameraWatchers();

                videoPollTimer = setInterval(function () {{
                    const vid = document.querySelector("#ar-wrapper video");
                    if (vid && vid.readyState >= 2 && vid.videoWidth > 0) {{
                        markCameraActive();
                    }}
                }}, 500);

                startTimeout = setTimeout(function () {{
                    stopCameraWatchers();
                    const vid = document.querySelector("#ar-wrapper video");
                    if (vid && vid.readyState >= 2 && vid.videoWidth > 0) {{
                        markCameraActive();
                        return;
                    }}
                    if (!arReady && arStarting) {{
                        if (IS_SIM_MODE) {{
                            enterNoCameraFallback("TIMEOUT");
                            return;
                        }}
                        arStarting = false;
                        startButton.disabled = false;
                        startButton.textContent = "Coba Lagi";
                        setStatus("GAGAL: Timeout menunggu kamera", "error");
                    }}
                }}, 25000);

                if (!arSystem) {{
                    if (IS_SIM_MODE) {{
                        enterNoCameraFallback("AR_SYSTEM_UNAVAILABLE");
                        return;
                    }}
                    stopCameraWatchers();
                    arStarting = false;
                    startButton.disabled = false;
                    startButton.textContent = "Coba Lagi";
                    setStatus("GAGAL: Sistem AR belum siap", "error");
                    return;
                }}

                try {{
                    await arSystem.start();
                }} catch (err) {{
                    const errMsg = (err && (err.message || JSON.stringify(err))) || "VIDEO_FAIL";
                    if (IS_SIM_MODE) {{
                        enterNoCameraFallback(errMsg);
                        return;
                    }}
                    stopCameraWatchers();
                    arStarting = false;
                    startButton.disabled = false;
                    startButton.textContent = "Coba Lagi";
                    setStatus("GAGAL: " + errMsg, "error");
                }}
            }});

            if (scene.hasLoaded) {{
                initializeAR();
            }} else {{
                scene.addEventListener("loaded", initializeAR, {{ once: true }});
            }}
        </script>
    </body>
    </html>
    """
    components.html(ar_html, height=620)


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

    [data-testid="stBaseButton-primary"],
    [data-testid="stBaseButton-primary"] p,
    [data-testid="stBaseButton-primary"] span,
    [data-testid="stBaseButton-primary"] div {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }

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

    st.markdown("## 🌱 Selamat Datang!")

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
            render_animal_card(hewan, i)

    show_active_3d_viewer("beranda")

    st.write("")

    st.markdown("## ✨ Fitur Aplikasi")

    fitur = [
        ("📚", "Katalog Fauna", "Melihat koleksi hewan langka Indonesia."),
        ("🔎", "Detail Fauna", "Mempelajari informasi lengkap setiap hewan."),
        ("📷", "AR Scanner", "Memindai kartu dan melihat model hewan 3D."),
        ("🌳", "Edukasi Konservasi", "Mengenal ancaman dan upaya pelestarian."),
        ("📝", "Kuis Pengetahuan", "Menguji pengetahuan tentang fauna Indonesia."),
        ("🌐", "Berbasis Web", "Dapat diakses melalui browser laptop dan HP.")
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
            render_animal_card(hewan, i)

    show_active_3d_viewer("katalog")


# =====================================================
# 8. DETAIL FAUNA
# =====================================================

elif menu == "Detail Fauna":

    st.markdown("## 🔎 Detail Fauna")

    st.write("Pilih salah satu hewan untuk melihat informasi lengkap.")

    pilihan = st.selectbox("Pilih hewan", [h["nama"] for h in fauna])

    hewan = next(h for h in fauna if h["nama"] == pilihan)

    st.write("")

    col1, col2 = st.columns([1, 1.2])

    with col1:
        show_animal_image(hewan.get("gambar"), hewan["nama"])
        st.markdown("### 🧊 Tampilan 3D")
        show_3d_button(hewan, f"detail_{hewan['nama']}")

    with col2:
        st.markdown(f"## {hewan['nama']}")
        st.caption(hewan["ilmiah"])
        st.divider()
        st.markdown("**📍 Asal**")
        st.write(hewan["asal"])
        st.markdown("**🌿 Habitat**")
        st.write(hewan["habitat"])
        st.markdown("**🍃 Makanan**")
        st.write(hewan["makanan"])
        st.markdown("**🛡️ Status Konservasi**")
        st.info(hewan["status"])

    show_active_3d_viewer("detail")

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

    targets_ada = os.path.exists(
        os.path.join(BASE_DIR, "static", "markers", "targets.mind")
    )

    has_valid_external_url = (
        bool(WEBAR_EXTERNAL_URL)
        and WEBAR_EXTERNAL_URL.startswith(("http://", "https://"))
        and "jelajah-fauna-nusantara.streamlit.app" not in WEBAR_EXTERNAL_URL
    )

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

            st.selectbox(
                "Pilih kartu target",
                ["Auto (MindAR)", "Komodo", "Orangutan", "Badak Jawa"],
                key="ar_target_choice"
            )

            st.radio(
                "Mode pemindaian",
                ["Deteksi Otomatis (MindAR)", "Simulasi Scan (Fallback)"],
                key="ar_scan_mode",
                horizontal=True
            )

            if "Simulasi" in st.session_state.ar_scan_mode:
                st.slider(
                    "Jeda simulasi setelah kamera aktif / fallback (detik)",
                    min_value=0,
                    max_value=8,
                    key="ar_auto_sim_delay"
                )

            st.html('<span id="ar-scanner-marker" style="display:none;"></span>')
            if has_valid_external_url:
                st.link_button(
                    "🚀 Buka AR Scanner",
                    WEBAR_EXTERNAL_URL,
                    type="primary",
                    use_container_width=True
                )
            else:
                if st.button(
                    "🚀 Buka AR Scanner",
                    key="buka_ar_scanner_inline",
                    type="primary",
                    use_container_width=True
                ):
                    st.session_state.show_ar_scanner = True
                    st.rerun()

            if not targets_ada:
                st.caption(
                    "⚠️ File `static/markers/targets.mind` belum terdeteksi di folder proyek."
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

    if st.session_state.show_ar_scanner and not has_valid_external_url:
        st.write("")
        with st.container(border=True):
            col_hdr, col_btn = st.columns([0.82, 0.18], vertical_alignment="center")
            with col_hdr:
                st.markdown("### 📷 Panel AR Scanner")
                st.caption("Tekan tombol Mulai Kamera di dalam panel lalu izinkan akses kamera.")
            with col_btn:
                if st.button("✖ Tutup", key="tutup_ar_scanner", use_container_width=True):
                    st.session_state.show_ar_scanner = False
                    st.rerun()

            render_embedded_ar_scanner(
                selected_target=st.session_state.ar_target_choice,
                scan_mode=st.session_state.ar_scan_mode,
                auto_sim_delay=st.session_state.ar_auto_sim_delay
            )

    st.write("")

    st.warning(
        """
        **Petunjuk penggunaan:**

        1. Pilih kartu target (atau biarkan `Auto (MindAR)`).
        2. Tekan tombol **Buka AR Scanner** di atas.
        3. Tekan **Mulai Kamera** dan izinkan akses kamera pada browser.
        4. Pada mode *Deteksi Otomatis*, arahkan kamera ke kartu marker; pada mode *Simulasi Scan*, model 3D akan muncul setelah jeda (atau otomatis masuk mode fallback jika kamera gagal/`VIDEO_FAIL`).
        """
    )

    st.info(
        "Jika suatu saat WebAR di-hosting pada domain/URL terpisah (misalnya GitHub Pages), atur `WEBAR_EXTERNAL_URL` agar tombol membuka halaman penuh langsung."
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

        with st.expander(f"🌿 Pelestarian {hewan['nama']}"):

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
            "opsi": ["Kalimantan", "Ujung Kulon", "Sulawesi", "Papua"],
            "jawaban": "Ujung Kulon"
        },
        {
            "soal": "Apa nama ilmiah Komodo?",
            "opsi": ["Pongo spp.", "Varanus komodoensis", "Rhinoceros sondaicus", "Panthera tigris"],
            "jawaban": "Varanus komodoensis"
        },
        {
            "soal": "Apa ancaman utama bagi Orangutan?",
            "opsi": ["Kerusakan hutan", "Salju", "Gunung es", "Kekurangan air laut"],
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

                st.markdown(f"**Pertanyaan {i + 1}**")
                st.write(soal["soal"])
                jawaban = st.radio("Pilih jawaban:", soal["opsi"], key=f"soal_{i}")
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

        nilai = int((skor / len(pertanyaan)) * 100)

        st.divider()
        st.markdown("## 🎉 Hasil Kuis")

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Nilai Kamu", f"{nilai}/100")
        with col2:
            st.metric("Jawaban Benar", f"{skor}/{len(pertanyaan)}")

        if nilai == 100:
            st.success("Luar biasa! Semua jawaban kamu benar. 🌟")
        elif nilai >= 60:
            st.info("Bagus! Kamu sudah cukup mengenal fauna Indonesia. 👏")
        else:
            st.warning("Tetap semangat! Pelajari kembali materi fauna dan coba lagi. 💪")

        with st.expander("📖 Lihat Pembahasan Jawaban"):
            for i, soal in enumerate(pertanyaan):
                benar = (jawaban_user[i] == soal["jawaban"])
                if benar:
                    st.success(f"{i + 1}. Benar — {soal['jawaban']}")
                else:
                    st.error(f"{i + 1}. Jawaban benar: {soal['jawaban']}")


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
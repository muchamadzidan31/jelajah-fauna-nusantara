// ========================================
// 0. SISTEM LOG DIAGNOSTIK
// ========================================

const ARLogger = (function () {

    const logs = [];
    const MAX_LOGS = 100;

    function write(type, message, detail) {

        const entry = {
            time: new Date().toLocaleString("id-ID"),
            type: type,
            message: String(message),
            detail: detail ? String(detail) : ""
        };

        // Batasi log agar penggunaan memori tetap kecil
        if (logs.length >= MAX_LOGS) {
            logs.shift();
        }

        logs.push(entry);

        // Console hanya untuk pemeriksaan tambahan
        if (type === "ERROR") {
            console.error("[AR]", message, detail || "");
        } else if (type === "WARNING") {
            console.warn("[AR]", message, detail || "");
        } else {
            console.log("[AR]", message, detail || "");
        }
    }

    function info(message, detail) {
        write("INFO", message, detail);
    }

    function warning(message, detail) {
        write("WARNING", message, detail);
    }

    function error(message, detail) {
        write("ERROR", message, detail);
    }

    function download() {

        const header = [
            "==========================================",
            "JELAJAH FAUNA NUSANTARA",
            "AR SCANNER DIAGNOSTIC LOG",
            "==========================================",
            "Waktu unduhan: " + new Date().toLocaleString("id-ID"),
            "URL: " + window.location.href,
            "Browser: " + navigator.userAgent,
            "Secure Context: " + window.isSecureContext,
            "MediaDevices: " + !!navigator.mediaDevices,
            "getUserMedia: " + !!(
                navigator.mediaDevices &&
                navigator.mediaDevices.getUserMedia
            ),
            "Berjalan di iframe: " + (window.self !== window.top),
            "Jumlah log: " + logs.length,
            "==========================================",
            ""
        ].join("\n");

        const content = logs.map(function (log, index) {

            return [
                "[" + (index + 1) + "]",
                "Waktu: " + log.time,
                "Tipe: " + log.type,
                "Pesan: " + log.message,
                "Detail: " + log.detail,
                "------------------------------------------"
            ].join("\n");

        }).join("\n");

        const blob = new Blob(
            [header + content],
            { type: "text/plain;charset=utf-8" }
        );

        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");

        link.href = url;
        link.download = "ar-log.txt";

        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);

        // Lepaskan URL sementara setelah proses unduhan
        setTimeout(function () {
            URL.revokeObjectURL(url);
        }, 1500);

        info("File log diagnostik diminta untuk diunduh.");
    }

    return {
        info: info,
        warning: warning,
        error: error,
        download: download
    };

})();


// ========================================
// 1. TANGKAP ERROR JAVASCRIPT
// ========================================

window.addEventListener("error", function (event) {

    ARLogger.error(
        "JavaScript Error",
        (event.message || "Error tidak diketahui") +
        " | File: " + (event.filename || "-") +
        " | Baris: " + (event.lineno || "-") +
        " | Kolom: " + (event.colno || "-")
    );

});


// ========================================
// 2. TANGKAP PROMISE ERROR
// ========================================

window.addEventListener("unhandledrejection", function (event) {

    const reason = event.reason;

    ARLogger.error(
        "Unhandled Promise Rejection",
        reason && reason.message
            ? reason.message
            : String(reason)
    );

});


// ========================================
// 3. DATA FAUNA
// ========================================

const animals = {

    0: {
        name: "Komodo",
        description:
            "Komodo merupakan kadal terbesar di dunia yang hidup secara alami di Indonesia.",
        model: "../models/komodo.glb"
    },

    1: {
        name: "Orangutan",
        description:
            "Orangutan merupakan primata yang hidup di hutan Sumatra dan Kalimantan.",
        model: "../models/orangutan.glb"
    },

    2: {
        name: "Badak Jawa",
        description:
            "Badak Jawa merupakan salah satu spesies badak paling langka di dunia.",
        model: "../models/badak-jawa.glb"
    }

};


// ========================================
// 4. ELEMENT HTML
// ========================================

const scene = document.getElementById("ar-scene");

const statusText = document.getElementById("status");
const animalName = document.getElementById("animal-name");
const animalDescription = document.getElementById("animal-description");

const startButton = document.getElementById("start-camera-button");
const downloadButton = document.getElementById("download-log-button");

const targetIds = [
    "target-komodo",
    "target-orangutan",
    "target-badak"
];


// ========================================
// 5. STATUS APLIKASI
// ========================================

let arSystem = null;

let arReady = false;
let arStarting = false;
let arInitialized = false;
let hasError = false;

let activeTarget = null;
let startTimeout = null;

const modelStates = {};
const modelElements = {};


// ========================================
// 6. FUNGSI STATUS
// ========================================

function setStatus(message) {

    if (statusText) {
        statusText.textContent = message;
    }

}


// ========================================
// 7. FUNGSI ERROR
// ========================================

function showError(message) {

    arStarting = false;
    hasError = true;

    if (startTimeout) {
        clearTimeout(startTimeout);
        startTimeout = null;
    }

    setStatus(message);

    startButton.disabled = false;
    startButton.textContent = "Muat Ulang Scanner";

    ARLogger.error("Aplikasi mengalami error.", message);

}


// ========================================
// 8. TOMBOL UNDUH LOG
// ========================================

if (downloadButton) {

    downloadButton.addEventListener("click", function () {

        ARLogger.info("Pengguna menekan tombol Unduh Log.");

        ARLogger.download();

    });

}


// ========================================
// 9. INISIALISASI SCENE
// ========================================

function initializeAR() {

    if (arInitialized) {
        return;
    }

    ARLogger.info("Memulai inisialisasi AR.");

    // Periksa A-Frame
    if (!window.AFRAME) {

        showError(
            "A-Frame gagal dimuat. Periksa koneksi internet."
        );

        return;
    }

    ARLogger.info("A-Frame berhasil dimuat.");

    // Periksa library MindAR
    if (window.AR_LIBRARY_ERRORS && window.AR_LIBRARY_ERRORS.length) {

        showError(window.AR_LIBRARY_ERRORS.join(", "));

        return;
    }

    // Periksa MindAR System
    if (!scene || !scene.systems["mindar-image-system"]) {

        showError(
            "MindAR tidak ditemukan. Periksa library MindAR."
        );

        return;
    }

    arSystem = scene.systems["mindar-image-system"];

    arInitialized = true;

    ARLogger.info("MindAR Image System berhasil diinisialisasi.");

    // Pasang event setiap marker
    targetIds.forEach(function (id, index) {

        const target = document.getElementById(id);

        if (!target) {

            ARLogger.error(
                "Target tidak ditemukan.",
                id
            );

            return;
        }

        target.addEventListener("targetFound", function () {

            ARLogger.info(
                "Marker ditemukan.",
                animals[index].name
            );

            showAnimal(index);

        });

        target.addEventListener("targetLost", function () {

            ARLogger.info(
                "Marker tidak lagi terdeteksi.",
                animals[index].name
            );

            resetAnimal(index);

        });

    });

    startButton.disabled = false;
    startButton.textContent = "Mulai Kamera";

    setStatus("Scanner siap. Tekan tombol Mulai Kamera.");

    ARLogger.info("Inisialisasi AR selesai.");

}


// ========================================
// 10. EVENT AR READY
// ========================================

scene.addEventListener("arReady", function () {

    arReady = true;
    arStarting = false;

    if (startTimeout) {
        clearTimeout(startTimeout);
        startTimeout = null;
    }

    setStatus(
        "Kamera aktif. Arahkan kamera ke kartu edukasi."
    );

    startButton.style.display = "none";

    ARLogger.info(
        "AR READY: Kamera berhasil diaktifkan."
    );

});


// ========================================
// 11. EVENT AR ERROR
// ========================================

scene.addEventListener("arError", function (event) {

    let detail = "";

    try {
        detail = JSON.stringify(event.detail || {});
    } catch (error) {
        detail = String(event.detail || "Tidak ada detail error");
    }

    ARLogger.error(
        "MindAR mengirimkan event arError.",
        detail
    );

    showError(
        "Kamera gagal diaktifkan. Periksa izin kamera dan koneksi internet."
    );

});


// ========================================
// 12. MULAI KAMERA
// ========================================

async function startAR() {

    if (!arSystem || arStarting || arReady || hasError) {

        ARLogger.warning(
            "Permintaan mulai AR dibatalkan.",
            "System: " + !!arSystem +
            " | Starting: " + arStarting +
            " | Ready: " + arReady +
            " | Error: " + hasError
        );

        return;
    }

    ARLogger.info("Pengguna menekan tombol Mulai Kamera.");

    // Pemeriksaan HTTPS
    if (!window.isSecureContext) {

        showError(
            "Halaman harus dibuka menggunakan HTTPS."
        );

        return;
    }

    // Pemeriksaan dukungan kamera browser
    if (
        !navigator.mediaDevices ||
        !navigator.mediaDevices.getUserMedia
    ) {

        showError(
            "Browser tidak mendukung akses kamera. Gunakan Google Chrome."
        );

        return;
    }

    ARLogger.info(
        "Pemeriksaan browser berhasil.",
        "HTTPS: " + window.isSecureContext +
        " | MediaDevices: " + !!navigator.mediaDevices +
        " | getUserMedia: " + !!navigator.mediaDevices.getUserMedia +
        " | Iframe: " + (window.self !== window.top)
    );

    arStarting = true;

    startButton.disabled = true;
    startButton.textContent = "Mengaktifkan Kamera...";

    setStatus(
        "Meminta akses kamera dan menyiapkan pelacakan gambar..."
    );

    ARLogger.info("Memanggil arSystem.start().");

    // Peringatan jika belum ada event arReady
    startTimeout = setTimeout(function () {

        if (!arReady && arStarting) {

            ARLogger.warning(
                "Kamera belum memberikan event arReady setelah 20 detik.",
                "Periksa izin kamera, browser, iframe, dan koneksi internet."
            );

            setStatus(
                "Kamera masih disiapkan. Jika terlalu lama, unduh log diagnostik."
            );

        }

    }, 20000);

    try {

        const result = arSystem.start();

        // Tangani Promise jika tersedia
        if (result && typeof result.then === "function") {

            await result;

            ARLogger.info(
                "Promise arSystem.start() berhasil diselesaikan."
            );

        }

    } catch (error) {

        ARLogger.error(
            "arSystem.start() gagal.",
            (error.name || "Error") + ": " +
            (error.message || String(error))
        );

        showError(
            "Tidak dapat membuka kamera: " +
            (error.message || error.name || "Kesalahan tidak diketahui")
        );

    }

}


// ========================================
// 13. EVENT TOMBOL KAMERA
// ========================================

startButton.addEventListener("click", function () {

    if (hasError) {

        ARLogger.info("Pengguna memilih memuat ulang scanner.");

        window.location.reload();

        return;
    }

    startAR();

});


// ========================================
// 14. MEMUAT MODEL 3D
// ========================================

function loadAnimalModel(index) {

    const animal = animals[index];

    const target = document.getElementById(targetIds[index]);

    if (!animal || !target) {

        ARLogger.warning(
            "Data fauna atau target tidak ditemukan.",
            "Index: " + index
        );

        return;
    }

    // Model sudah berhasil dimuat
    if (modelStates[index] === "loaded") {

        setStatus(animal.name + " berhasil ditampilkan!");

        return;
    }

    // Model sedang dimuat
    if (modelStates[index] === "loading") {

        setStatus("Model " + animal.name + " sedang dimuat...");

        return;
    }

    modelStates[index] = "loading";

    setStatus("Memuat model 3D " + animal.name + "...");

    ARLogger.info(
        "Mulai memuat model 3D.",
        animal.name + " | " + animal.model
    );

    const model = document.createElement("a-gltf-model");

    modelElements[index] = model;

    model.setAttribute("src", animal.model);
    model.setAttribute("position", "0 0 0.1");
    model.setAttribute("rotation", "0 0 0");
    model.setAttribute("scale", "0.3 0.3 0.3");

    // Model berhasil dimuat
    model.addEventListener("model-loaded", function () {

        modelStates[index] = "loaded";

        ARLogger.info(
            "Model 3D berhasil dimuat.",
            animal.name
        );

        if (activeTarget === index) {

            setStatus(animal.name + " berhasil ditampilkan!");

        }

    });

    // Model gagal dimuat
    model.addEventListener("model-error", function (event) {

        modelStates[index] = "error";

        let detail = "";

        try {
            detail = JSON.stringify(event.detail || {});
        } catch (error) {
            detail = String(event.detail || "");
        }

        ARLogger.error(
            "Model 3D gagal dimuat.",
            animal.name + " | " + detail
        );

        // Hapus model yang gagal agar dapat dicoba kembali
        if (model.parentNode) {
            model.parentNode.removeChild(model);
        }

        modelElements[index] = null;

        if (activeTarget === index) {

            setStatus(
                "Model " + animal.name + " gagal dimuat. Periksa koneksi internet."
            );

        }

    });

    target.appendChild(model);

}


// ========================================
// 15. MARKER DITEMUKAN
// ========================================

function showAnimal(index) {

    const animal = animals[index];

    if (!animal) {

        ARLogger.warning(
            "Marker dengan index tidak dikenal.",
            index
        );

        return;
    }

    activeTarget = index;

    animalName.textContent = animal.name;
    animalDescription.textContent = animal.description;

    ARLogger.info(
        "Menampilkan informasi fauna.",
        animal.name
    );

    loadAnimalModel(index);

}


// ========================================
// 16. MARKER HILANG
// ========================================

function resetAnimal(index) {

    if (activeTarget !== index) {
        return;
    }

    activeTarget = null;

    animalName.textContent = "Belum ada hewan terdeteksi";

    animalDescription.textContent =
        "Arahkan kamera ke kartu Komodo, Orangutan, atau Badak Jawa.";

    setStatus("Arahkan kamera ke kartu edukasi.");

}


// ========================================
// 17. JALANKAN SETELAH SCENE SIAP
// ========================================

ARLogger.info("File ar.js berhasil dimuat.");

if (window.AR_LIBRARY_ERRORS && window.AR_LIBRARY_ERRORS.length) {

    window.AR_LIBRARY_ERRORS.forEach(function (message) {
        ARLogger.error("Library Error", message);
    });

}

if (scene) {

    if (scene.hasLoaded) {

        initializeAR();

    } else {

        ARLogger.info("Menunggu scene A-Frame selesai dimuat.");

        scene.addEventListener(
            "loaded",
            initializeAR,
            { once: true }
        );

    }

} else {

    showError("Elemen a-scene tidak ditemukan.");

}
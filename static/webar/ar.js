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

        if (logs.length >= MAX_LOGS) {
            logs.shift();
        }

        logs.push(entry);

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
// 1. TANGKAP ERROR JAVASCRIPT & PROMISE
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
// 2. DATA FAUNA & MODEL
// ========================================

const animals = {

    0: {
        name: "Komodo",
        description:
            "Komodo merupakan kadal terbesar di dunia yang hidup secara alami di Indonesia.",
        model: "../models/komodo10.glb",
        scale: "0.35 0.35 0.35",
        position: "0 0 0.08",
        rotation: "0 0 0"
    },

    1: {
        name: "Orangutan",
        description:
            "Orangutan merupakan primata yang hidup di hutan Sumatra dan Kalimantan.",
        model: "../models/orangutan.glb",
        scale: "0.35 0.35 0.35",
        position: "0 0 0.08",
        rotation: "0 0 0"
    },

    2: {
        name: "Badak Jawa",
        description:
            "Badak Jawa merupakan salah satu spesies badak paling langka di dunia.",
        model: "../models/badak-jawa.glb",
        scale: "0.35 0.35 0.35",
        position: "0 0 0.08",
        rotation: "0 0 0"
    }

};


// ========================================
// 3. ELEMENT HTML & STATUS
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
// 4. FUNGSI STATUS & ERROR
// ========================================

function setStatus(message) {

    if (statusText) {
        statusText.textContent = message;
    }

}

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
// 5. TOMBOL UNDUH LOG
// ========================================

if (downloadButton) {

    downloadButton.addEventListener("click", function () {

        ARLogger.info("Pengguna menekan tombol Unduh Log.");
        ARLogger.download();

    });

}


// ========================================
// 6. INISIALISASI SCENE & MARKER
// ========================================

function bindTargetEvents() {

    targetIds.forEach(function (id, index) {

        const target = document.getElementById(id);

        if (!target) {
            ARLogger.error("Target tidak ditemukan.", id);
            return;
        }

        target.addEventListener("targetFound", function () {

            ARLogger.info("Marker ditemukan.", animals[index].name);
            showAnimal(index);

        });

        target.addEventListener("targetLost", function () {

            ARLogger.info("Marker tidak lagi terdeteksi.", animals[index].name);
            resetAnimal(index);

        });

    });

}

function initializeAR() {

    if (arInitialized) {
        return;
    }

    ARLogger.info("Memulai inisialisasi AR.");

    if (!window.AFRAME) {
        showError("A-Frame gagal dimuat. Periksa koneksi internet.");
        return;
    }

    if (window.AR_LIBRARY_ERRORS && window.AR_LIBRARY_ERRORS.length) {
        showError(window.AR_LIBRARY_ERRORS.join(", "));
        return;
    }

    if (!scene || !scene.systems || !scene.systems["mindar-image-system"]) {
        showError("MindAR tidak ditemukan. Periksa library MindAR.");
        return;
    }

    arSystem = scene.systems["mindar-image-system"];
    arInitialized = true;

    ARLogger.info("MindAR Image System berhasil diinisialisasi.");

    bindTargetEvents();

    startButton.disabled = false;
    startButton.textContent = "Mulai Kamera";

    setStatus("Scanner siap. Tekan tombol Mulai Kamera.");

    ARLogger.info("Inisialisasi AR selesai.");

}


// ========================================
// 7. EVENT AR READY & AR ERROR
// ========================================

if (scene) {

    scene.addEventListener("arReady", function () {

        arReady = true;
        arStarting = false;
        hasError = false;

        if (startTimeout) {
            clearTimeout(startTimeout);
            startTimeout = null;
        }

        setStatus("Kamera aktif. Arahkan kamera ke kartu edukasi.");
        startButton.style.display = "none";

        ARLogger.info("AR READY: Kamera dan pelacakan gambar aktif.");

    });

    scene.addEventListener("arError", function (event) {

        let detail = "";

        try {
            detail = JSON.stringify(event.detail || {});
        } catch (err) {
            detail = String(event.detail || "Tidak ada detail error");
        }

        ARLogger.error("MindAR mengirimkan event arError.", detail);

        showError(
            "Kamera gagal diaktifkan. Periksa izin kamera, HTTPS, dan file targets.mind."
        );

    });

}


// ========================================
// 8. MULAI KAMERA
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

    if (!window.isSecureContext) {
        showError("Halaman harus dibuka menggunakan HTTPS atau localhost.");
        return;
    }

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        showError("Browser tidak mendukung akses kamera. Gunakan Google Chrome.");
        return;
    }

    arStarting = true;

    startButton.disabled = true;
    startButton.textContent = "Mengaktifkan Kamera...";

    setStatus("Meminta akses kamera dan memuat target marker...");

    ARLogger.info("Memanggil arSystem.start().");

    startTimeout = setTimeout(function () {

        if (!arReady && arStarting) {

            ARLogger.warning(
                "Kamera belum memberikan event arReady setelah 20 detik.",
                "Periksa izin kamera, file targets.mind, dan koneksi."
            );

            setStatus(
                "Kamera masih disiapkan. Jika terlalu lama, unduh log diagnostik."
            );

        }

    }, 20000);

    try {

        const result = arSystem.start();

        if (result && typeof result.then === "function") {
            await result;
            ARLogger.info("Promise arSystem.start() berhasil diselesaikan.");
        }

        if (!arReady) {
            arReady = true;
            arStarting = false;
            if (startTimeout) {
                clearTimeout(startTimeout);
                startTimeout = null;
            }
            startButton.style.display = "none";
            setStatus("Kamera aktif. Arahkan kamera ke kartu edukasi.");
        }

    } catch (error) {

        ARLogger.error(
            "arSystem.start() gagal.",
            (error.name || "Error") + ": " + (error.message || String(error))
        );

        showError(
            "Tidak dapat membuka kamera: " +
            (error.message || error.name || "Kesalahan tidak diketahui")
        );

    }

}

if (startButton) {

    startButton.addEventListener("click", function () {

        if (hasError) {
            ARLogger.info("Pengguna memilih memuat ulang scanner.");
            window.location.reload();
            return;
        }

        startAR();

    });

}


// ========================================
// 9. MEMUAT & MENAMPILKAN MODEL 3D
// ========================================

function loadAnimalModel(index) {

    const animal = animals[index];
    const target = document.getElementById(targetIds[index]);

    if (!animal || !target) {
        ARLogger.warning("Data fauna atau target tidak ditemukan.", "Index: " + index);
        return;
    }

    if (modelElements[index]) {
        modelElements[index].setAttribute("visible", "true");

        if (modelStates[index] === "loaded") {
            setStatus(animal.name + " berhasil ditampilkan!");
        } else {
            setStatus("Model " + animal.name + " sedang dimuat...");
        }
        return;
    }

    modelStates[index] = "loading";
    setStatus("Memuat model 3D " + animal.name + "...");

    ARLogger.info("Mulai memuat model 3D.", animal.name + " | " + animal.model);

    const model = document.createElement("a-gltf-model");
    modelElements[index] = model;

    model.setAttribute("src", animal.model);
    model.setAttribute("position", animal.position || "0 0 0.08");
    model.setAttribute("rotation", animal.rotation || "0 0 0");
    model.setAttribute("scale", animal.scale || "0.35 0.35 0.35");
    model.setAttribute("visible", "true");

    model.addEventListener("model-loaded", function () {

        modelStates[index] = "loaded";
        ARLogger.info("Model 3D berhasil dimuat.", animal.name);

        if (activeTarget === index) {
            setStatus(animal.name + " berhasil ditampilkan!");
        }

    });

    model.addEventListener("model-error", function (event) {

        modelStates[index] = "error";

        let detail = "";
        try {
            detail = JSON.stringify(event.detail || {});
        } catch (err) {
            detail = String(event.detail || "");
        }

        ARLogger.error("Model 3D gagal dimuat.", animal.name + " | " + detail);

        if (model.parentNode) {
            model.parentNode.removeChild(model);
        }

        modelElements[index] = null;

        if (activeTarget === index) {
            setStatus("Model " + animal.name + " gagal dimuat. Periksa file " + animal.model);
        }

    });

    target.appendChild(model);

}


// ========================================
// 10. MARKER DITEMUKAN & HILANG
// ========================================

function showAnimal(index) {

    const animal = animals[index];

    if (!animal) {
        ARLogger.warning("Marker dengan index tidak dikenal.", index);
        return;
    }

    activeTarget = index;

    animalName.textContent = animal.name;
    animalDescription.textContent = animal.description;

    ARLogger.info("Menampilkan informasi fauna.", animal.name);

    loadAnimalModel(index);

}

function resetAnimal(index) {

    if (modelElements[index]) {
        modelElements[index].setAttribute("visible", "false");
    }

    if (activeTarget !== index) {
        return;
    }

    activeTarget = null;

    animalName.textContent = "Belum ada hewan terdeteksi";
    animalDescription.textContent =
        "Arahkan kamera ke kartu Komodo, Orangutan, atau Badak Jawa.";

    setStatus("Marker hilang. Arahkan kamera ke kartu edukasi.");

}


// ========================================
// 11. JALANKAN INISIALISASI
// ========================================

ARLogger.info("File ar.js berhasil dimuat.");

if (window.AR_LIBRARY_ERRORS && window.AR_LIBRARY_ERRORS.length) {
    window.AR_LIBRARY_ERRORS.forEach(function (message) {
        ARLogger.error("Library Error", message);
    });
}

function tryInit() {

    if (arInitialized) {
        return;
    }

    if (scene && scene.systems && scene.systems["mindar-image-system"]) {
        initializeAR();
    }

}

if (scene) {

    if (scene.hasLoaded) {
        tryInit();
    }

    scene.addEventListener("loaded", tryInit, { once: true });
    window.addEventListener("load", tryInit, { once: true });

} else {
    showError("Elemen a-scene tidak ditemukan.");
}
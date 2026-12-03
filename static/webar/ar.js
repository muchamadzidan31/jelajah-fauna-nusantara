// ========================================
// 1. DATA FAUNA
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
// 2. ELEMENT HTML
// ========================================

const scene = document.querySelector("a-scene");

const overlay = document.getElementById("loading-overlay");
const loadingTitle = document.getElementById("loading-title");
const loadingDetail = document.getElementById("loading-detail");
const progressFill = document.getElementById("progress-fill");
const progressStep = document.getElementById("progress-step");
const startButton = document.getElementById("start-camera-button");
const spinner = document.getElementById("loading-spinner");

const statusText = document.getElementById("status");
const animalName = document.getElementById("animal-name");
const animalDescription = document.getElementById("animal-description");

const targetIds = [
    "target-komodo",
    "target-orangutan",
    "target-badak"
];


// ========================================
// 3. STATE APLIKASI
// ========================================

let arSystem = null;

let sceneInitialized = false;
let arStarted = false;
let arStarting = false;
let arReady = false;

let activeTarget = null;

let stageTimer = null;
let timeoutTimer = null;

const modelStates = {};


// ========================================
// 4. TIMER
// ========================================

function clearARTimers() {
    if (stageTimer !== null) {
        clearTimeout(stageTimer);
        stageTimer = null;
    }

    if (timeoutTimer !== null) {
        clearTimeout(timeoutTimer);
        timeoutTimer = null;
    }
}


// ========================================
// 5. PROGRESS LOADING
// ========================================

function updateProgress(step, title, detail) {
    const percentage = (step / 4) * 100;

    if (loadingTitle) {
        loadingTitle.textContent = title;
    }

    if (loadingDetail) {
        loadingDetail.textContent = detail;
    }

    if (progressFill) {
        progressFill.style.width = percentage + "%";
    }

    if (progressStep) {
        progressStep.textContent =
            "Tahap " + step + " dari 4";
    }
}


// ========================================
// 6. MENAMPILKAN ERROR LOADING
// ========================================

function showLoadingError(message) {
    clearARTimers();

    arStarting = false;

    if (spinner) {
        spinner.style.display = "none";
    }

    if (loadingTitle) {
        loadingTitle.textContent =
            "AR belum berhasil dimulai";
    }

    if (loadingDetail) {
        loadingDetail.textContent = message;
    }

    if (startButton) {
        startButton.disabled = false;
        startButton.textContent = "Coba Lagi";
        startButton.style.display = "block";
    }

    if (statusText) {
        statusText.textContent = message;
    }

    console.error("AR Loading Error:", message);
}


// ========================================
// 7. MENUTUP LOADING
// ========================================

function hideLoading() {
    if (overlay) {
        overlay.style.display = "none";
    }
}


// ========================================
// 8. ERROR JAVASCRIPT
// ========================================

window.addEventListener("error", function (event) {
    console.error(
        "JavaScript Error:",
        event.message,
        event.filename,
        event.lineno
    );

    if (!arReady && event.message) {
        showLoadingError(
            "Terjadi kesalahan JavaScript. Periksa file AR dan library."
        );
    }
});

window.addEventListener("unhandledrejection", function (event) {
    console.error(
        "Promise Error:",
        event.reason
    );

    if (!arReady) {
        showLoadingError(
            "Terjadi kesalahan ketika menyiapkan AR."
        );
    }
});


// ========================================
// 9. MEMASANG EVENT TARGET
// ========================================

function setupTargets() {
    targetIds.forEach(function (id, index) {
        const target = document.getElementById(id);

        if (!target) {
            console.error(
                "Target tidak ditemukan:",
                id
            );
            return;
        }

        target.addEventListener("targetFound", function () {
            showAnimal(index);
        });

        target.addEventListener("targetLost", function () {
            resetAnimal(index);
        });

        console.log(
            "Event target berhasil dipasang:",
            id
        );
    });
}


// ========================================
// 10. INISIALISASI SCENE
// ========================================

function initializeScene() {

    if (sceneInitialized) {
        return;
    }

    if (window.AR_LIBRARY_ERROR) {
        showLoadingError(
            window.AR_LIBRARY_ERROR
        );
        return;
    }

    if (!window.AFRAME) {
        showLoadingError(
            "A-Frame tidak berhasil dimuat. Periksa koneksi internet."
        );
        return;
    }

    arSystem = scene.systems["mindar-image-system"];

    if (!arSystem) {
        showLoadingError(
            "Sistem MindAR tidak ditemukan. Periksa library MindAR."
        );

        console.error(
            "mindar-image-system tidak ditemukan."
        );

        return;
    }

    // Pasang event target satu kali
    setupTargets();

    sceneInitialized = true;

    updateProgress(
        1,
        "Komponen berhasil disiapkan",
        "A-Frame dan MindAR berhasil dimuat. Kamera siap diaktifkan."
    );

    if (startButton) {
        startButton.disabled = false;
        startButton.textContent = "Mulai Kamera";
        startButton.style.display = "block";
    }

    if (statusText) {
        statusText.textContent =
            "Tekan Mulai Kamera untuk melanjutkan.";
    }

    console.log(
        "Scene AR berhasil disiapkan."
    );
}


// ========================================
// 11. MEMULAI KAMERA
// ========================================

function startAR() {

    if (!arSystem || arStarting || arReady) {
        return;
    }

    arStarting = true;
    arStarted = true;

    if (startButton) {
        startButton.disabled = true;
        startButton.style.display = "none";
    }

    if (spinner) {
        spinner.style.display = "block";
    }

    updateProgress(
        2,
        "Mengaktifkan kamera",
        "Meminta akses kamera dan menyiapkan perangkat..."
    );

    if (statusText) {
        statusText.textContent =
            "Mengaktifkan kamera...";
    }

    clearARTimers();

    // ------------------------------------
    // TAHAP 3: PEMROSESAN MARKER
    // ------------------------------------

    stageTimer = setTimeout(function () {

        if (!arReady) {

            updateProgress(
                3,
                "Menyiapkan pelacakan marker",
                "MindAR sedang memproses data marker dan menyiapkan pelacakan gambar. Mohon tunggu..."
            );

        }

    }, 3000);


    // ------------------------------------
    // BATAS WAKTU PEMERIKSAAN
    // ------------------------------------

    timeoutTimer = setTimeout(function () {

        if (!arReady) {

            arStarted = false;
            arStarting = false;

            showLoadingError(
                "AR belum siap setelah 30 detik. Periksa koneksi internet, izin kamera, dan file marker."
            );

        }

    }, 30000);


    // ------------------------------------
    // MENJALANKAN MINDAR
    // ------------------------------------

    try {

        const result = arSystem.start();

        if (result && typeof result.then === "function") {

            result.catch(function (error) {

                console.error(
                    "Start AR Error:",
                    error
                );

                if (!arReady) {

                    arStarted = false;
                    arStarting = false;

                    showLoadingError(
                        "Kamera gagal dimulai. Periksa izin kamera dan browser Chrome."
                    );

                }

            });

        }

    } catch (error) {

        console.error(
            "AR Initialization Error:",
            error
        );

        arStarted = false;
        arStarting = false;

        showLoadingError(
            "Gagal memulai AR: " + error.message
        );

    }
}


// ========================================
// 12. EVENT AR READY
// ========================================

scene.addEventListener("arReady", function () {

    clearARTimers();

    arReady = true;
    arStarted = true;
    arStarting = false;

    updateProgress(
        4,
        "Kamera berhasil diaktifkan!",
        "AR Scanner siap digunakan. Arahkan kamera ke kartu fauna."
    );

    if (statusText) {
        statusText.textContent =
            "Kamera siap. Arahkan ke kartu edukasi.";
    }

    console.log(
        "MindAR berhasil dijalankan."
    );

    setTimeout(function () {
        hideLoading();
    }, 1000);

});


// ========================================
// 13. EVENT AR ERROR
// ========================================

scene.addEventListener("arError", function (event) {

    console.error(
        "MindAR Error:",
        event.detail
    );

    arStarted = false;
    arStarting = false;

    showLoadingError(
        "MindAR gagal dijalankan. Periksa kamera, koneksi internet, dan kompatibilitas browser."
    );

});


// ========================================
// 14. TOMBOL MULAI / COBA LAGI
// ========================================

if (startButton) {

    startButton.addEventListener("click", function () {

        if (arReady || arStarting) {
            return;
        }

        if (!sceneInitialized) {
            initializeScene();
        }

        if (!arSystem) {
            return;
        }

        startAR();

    });

}


// ========================================
// 15. INFORMASI HEWAN
// ========================================

function updateAnimalInfo(index) {

    const animal = animals[index];

    if (!animal) {
        return;
    }

    animalName.textContent = animal.name;

    animalDescription.textContent =
        animal.description;

}


// ========================================
// 16. MEMUAT MODEL 3D
// ========================================

function loadAnimalModel(index) {

    const animal = animals[index];

    const target = document.getElementById(
        targetIds[index]
    );

    if (!animal || !target) {
        return;
    }


    // Model sudah berhasil dimuat
    if (modelStates[index] === "loaded") {

        statusText.textContent =
            animal.name + " berhasil ditampilkan!";

        return;
    }


    // Model sedang dimuat
    if (modelStates[index] === "loading") {

        statusText.textContent =
            "Model " + animal.name + " sedang dimuat...";

        return;
    }


    // Mulai memuat model
    modelStates[index] = "loading";

    statusText.textContent =
        "Mengunduh dan memproses model " +
        animal.name + "...";


    const model = document.createElement(
        "a-gltf-model"
    );

    model.setAttribute(
        "src",
        animal.model
    );

    model.setAttribute(
        "position",
        "0 0 0.1"
    );

    model.setAttribute(
        "rotation",
        "0 0 0"
    );

    model.setAttribute(
        "scale",
        "0.3 0.3 0.3"
    );


    // Model berhasil dimuat
    model.addEventListener(
        "model-loaded",
        function () {

            modelStates[index] = "loaded";

            console.log(
                "Model berhasil dimuat:",
                animal.name
            );

            if (activeTarget === index) {

                statusText.textContent =
                    animal.name + " berhasil ditampilkan!";

            }

        }
    );


    // Model gagal dimuat
    model.addEventListener(
        "model-error",
        function (event) {

            modelStates[index] = "error";

            console.error(
                "Model gagal dimuat:",
                animal.name,
                event.detail
            );

            if (activeTarget === index) {

                statusText.textContent =
                    "Gagal memuat model " +
                    animal.name +
                    ". Periksa file GLB dan koneksi internet.";

            }

        }
    );


    target.appendChild(model);

}


// ========================================
// 17. DETEKSI HEWAN
// ========================================

function showAnimal(index) {

    if (!animals[index]) {
        return;
    }

    activeTarget = index;

    updateAnimalInfo(index);

    loadAnimalModel(index);

    console.log(
        "Marker ditemukan:",
        animals[index].name
    );

}


// ========================================
// 18. RESET INFORMASI HEWAN
// ========================================

function resetAnimal(index) {

    if (activeTarget !== index) {
        return;
    }

    activeTarget = null;

    statusText.textContent =
        "Arahkan kamera ke kartu edukasi.";

    animalName.textContent =
        "Belum ada hewan terdeteksi";

    animalDescription.textContent =
        "Pindai kartu Komodo, Orangutan, atau Badak Jawa.";

}


// ========================================
// 19. MEMULAI SETELAH SCENE SIAP
// ========================================

if (!scene) {

    showLoadingError(
        "Elemen A-Frame tidak ditemukan."
    );

} else if (scene.hasLoaded) {

    initializeScene();

} else {

    scene.addEventListener(
        "loaded",
        initializeScene,
        { once: true }
    );

}


console.log(
    "AR JavaScript berhasil dimuat."
);
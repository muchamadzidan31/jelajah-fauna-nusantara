// ========================================
// DATA FAUNA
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
// ELEMENT HTML
// ========================================

const scene = document.querySelector("a-scene");
const statusText = document.getElementById("status");
const animalName = document.getElementById("animal-name");
const animalDescription = document.getElementById("animal-description");

const targetIds = [
    "target-komodo",
    "target-orangutan",
    "target-badak"
];

// ========================================
// STATE
// ========================================

const modelStates = {};

let activeTarget = null;
let arStarted = false;
let arReady = false;

function setStatus(message) {
    if (statusText) {
        statusText.textContent = message;
    }
}

// ========================================
// DIAGNOSTIK ERROR JAVASCRIPT
// ========================================

window.addEventListener("error", function (event) {
    console.error("JavaScript Error:", event.message);
    setStatus("Terjadi kesalahan JavaScript. Periksa kode AR.");
});

window.addEventListener("unhandledrejection", function (event) {
    console.error("Promise Error:", event.reason);
    setStatus("Terjadi kesalahan saat menjalankan AR.");
});

// ========================================
// MEMULAI MINDAR
// ========================================

function initializeAR() {
    if (arStarted) return;

    if (!window.AFRAME) {
        setStatus("A-Frame gagal dimuat. Periksa koneksi internet.");
        return;
    }

    const arSystem = scene.systems["mindar-image-system"];

    if (!arSystem) {
        setStatus("MindAR belum berhasil diinisialisasi.");
        console.error("mindar-image-system tidak ditemukan.");
        return;
    }

    arStarted = true;
    setStatus("Mengaktifkan kamera. Mohon tunggu...");

    try {
        const result = arSystem.start();

        if (result && typeof result.catch === "function") {
            result.catch(function (error) {
                console.error("AR Start Error:", error);
                setStatus(
                    "Kamera gagal dimulai. Periksa izin kamera dan browser."
                );
            });
        }
    } catch (error) {
        console.error("AR Initialization Error:", error);
        setStatus("Gagal memulai AR: " + error.message);
    }
}

// Pasang event sebelum kamera dimulai
scene.addEventListener("arReady", function () {
    arReady = true;

    setStatus("Kamera siap. Arahkan ke kartu edukasi.");

    console.log("MindAR berhasil dimulai.");
});

scene.addEventListener("arError", function (event) {
    console.error("MindAR Error:", event.detail);

    setStatus(
        "AR gagal dimulai. Periksa izin kamera, koneksi, dan kompatibilitas browser."
    );
});

// Tunggu A-Frame selesai dimuat
function waitForScene() {
    setStatus("Menyiapkan A-Frame dan MindAR...");

    if (scene.hasLoaded) {
        initializeAR();
    } else {
        scene.addEventListener("loaded", initializeAR, {
            once: true
        });
    }
}

waitForScene();

// Peringatan jika proses terlalu lama
setTimeout(function () {
    if (!arReady) {
        console.warn("AR belum siap setelah 20 detik.");

        if (arStarted) {
            setStatus(
                "AR masih memuat. Periksa koneksi internet atau file marker."
            );
        } else {
            setStatus(
                "MindAR belum berjalan. Periksa pemuatan library dan scene."
            );
        }
    }
}, 20000);

// ========================================
// INFORMASI FAUNA
// ========================================

function updateAnimalInfo(index) {
    const animal = animals[index];

    if (!animal) return;

    animalName.textContent = animal.name;
    animalDescription.textContent = animal.description;
}

// ========================================
// MEMUAT MODEL 3D
// ========================================

function loadAnimalModel(index) {
    const animal = animals[index];
    const target = document.getElementById(targetIds[index]);

    if (!animal || !target) return;

    if (modelStates[index] === "loaded") {
        setStatus("Hewan berhasil ditampilkan!");
        return;
    }

    if (modelStates[index] === "loading") {
        setStatus("Model 3D sedang dimuat...");
        return;
    }

    modelStates[index] = "loading";
    setStatus("Marker terdeteksi. Memuat model 3D...");

    const model = document.createElement("a-gltf-model");

    model.setAttribute("src", animal.model);
    model.setAttribute("position", "0 0 0.1");
    model.setAttribute("rotation", "0 0 0");
    model.setAttribute("scale", "0.3 0.3 0.3");

    model.addEventListener("model-loaded", function () {
        modelStates[index] = "loaded";

        if (activeTarget === index) {
            setStatus("Hewan berhasil ditampilkan!");
        }

        console.log("Model berhasil dimuat:", animal.name);
    });

    model.addEventListener("model-error", function (event) {
        modelStates[index] = "error";

        console.error("Model Error:", animal.name, event.detail);

        if (activeTarget === index) {
            setStatus("Gagal memuat model 3D. Periksa file GLB.");
        }
    });

    target.appendChild(model);
}

// ========================================
// DETEKSI MARKER
// ========================================

function showAnimal(index) {
    if (!animals[index]) return;

    activeTarget = index;

    updateAnimalInfo(index);
    loadAnimalModel(index);

    console.log("Marker ditemukan:", animals[index].name);
}

function resetAnimal(index) {
    if (activeTarget !== index) return;

    activeTarget = null;

    setStatus("Arahkan kamera ke kartu edukasi.");

    animalName.textContent = "Belum ada hewan terdeteksi";

    animalDescription.textContent =
        "Pindai kartu Komodo, Orangutan, atau Badak Jawa.";
}

targetIds.forEach(function (id, index) {
    const target = document.getElementById(id);

    if (!target) {
        console.error("Target tidak ditemukan:", id);
        return;
    }

    target.addEventListener("targetFound", function () {
        showAnimal(index);
    });

    target.addEventListener("targetLost", function () {
        resetAnimal(index);
    });
});

console.log("AR JavaScript berhasil dimuat.");
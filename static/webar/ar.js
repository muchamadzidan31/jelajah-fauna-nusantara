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

const scene = document.getElementById("ar-scene");

const statusText = document.getElementById("status");
const animalName = document.getElementById("animal-name");
const animalDescription = document.getElementById("animal-description");
const startButton = document.getElementById("start-camera-button");

const targetIds = [
    "target-komodo",
    "target-orangutan",
    "target-badak"
];


// ========================================
// 3. STATUS APLIKASI
// ========================================

let arSystem = null;
let arReady = false;
let arStarting = false;
let activeTarget = null;

const modelStates = {};


// ========================================
// 4. TAMPILKAN PESAN
// ========================================

function setStatus(message) {
    if (statusText) {
        statusText.textContent = message;
    }
}


// ========================================
// 5. TAMPILKAN ERROR
// ========================================

function showError(message) {
    arStarting = false;

    setStatus(message);

    startButton.disabled = false;
    startButton.textContent = "Muat Ulang Scanner";

    startButton.onclick = function () {
        window.location.reload();
    };

    console.error(message);
}


// ========================================
// 6. INISIALISASI SCENE
// ========================================

function initializeAR() {

    if (!window.AFRAME) {
        showError(
            "A-Frame gagal dimuat. Periksa koneksi internet."
        );
        return;
    }

    if (!scene.systems["mindar-image-system"]) {
        showError(
            "MindAR tidak ditemukan. Periksa library MindAR."
        );
        return;
    }

    arSystem = scene.systems["mindar-image-system"];

    // Pasang event target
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

    startButton.disabled = false;
    startButton.textContent = "Mulai Kamera";

    setStatus(
        "Scanner siap. Tekan tombol Mulai Kamera."
    );

    console.log("AR berhasil diinisialisasi.");
}


// ========================================
// 7. EVENT AR SIAP
// ========================================

scene.addEventListener("arReady", function () {

    arReady = true;
    arStarting = false;

    setStatus(
        "Kamera aktif. Arahkan kamera ke kartu edukasi."
    );

    startButton.style.display = "none";

    console.log("Kamera AR berhasil diaktifkan.");

});


// ========================================
// 8. EVENT AR ERROR
// ========================================

scene.addEventListener("arError", function (event) {

    console.error("MindAR Error:", event.detail);

    showError(
        "Kamera gagal diaktifkan. Periksa izin kamera dan koneksi internet."
    );

});


// ========================================
// 9. MULAI KAMERA
// ========================================

async function startAR() {

    if (!arSystem || arStarting || arReady) {
        return;
    }

    arStarting = true;

    startButton.disabled = true;
    startButton.textContent = "Mengaktifkan Kamera...";

    setStatus(
        "Meminta akses kamera dan menyiapkan pelacakan gambar..."
    );

    try {

        // Memulai MindAR setelah interaksi pengguna
        await arSystem.start();

        // Keberhasilan kamera tetap ditentukan oleh event arReady.
        // Jika Promise selesai lebih dahulu, tunggu event tersebut.

    } catch (error) {

        console.error("Gagal memulai kamera:", error);

        showError(
            "Tidak dapat membuka kamera. Pastikan halaman menggunakan HTTPS dan izin kamera sudah diberikan."
        );

    }

}


// ========================================
// 10. TOMBOL MULAI KAMERA
// ========================================

startButton.addEventListener("click", function () {

    if (startButton.textContent === "Muat Ulang Scanner") {
        window.location.reload();
        return;
    }

    startAR();

});


// ========================================
// 11. MEMUAT MODEL 3D
// ========================================

function loadAnimalModel(index) {

    const animal = animals[index];
    const target = document.getElementById(targetIds[index]);

    if (!animal || !target) {
        return;
    }

    // Model sudah berhasil dimuat
    if (modelStates[index] === "loaded") {
        setStatus(animal.name + " berhasil ditampilkan!");
        return;
    }

    // Hindari mengunduh model berulang kali
    if (modelStates[index] === "loading") {
        setStatus("Model " + animal.name + " sedang dimuat...");
        return;
    }

    modelStates[index] = "loading";

    setStatus("Memuat model 3D " + animal.name + "...");

    const model = document.createElement("a-gltf-model");

    model.setAttribute("src", animal.model);
    model.setAttribute("position", "0 0 0.1");
    model.setAttribute("rotation", "0 0 0");
    model.setAttribute("scale", "0.3 0.3 0.3");

    model.addEventListener("model-loaded", function () {

        modelStates[index] = "loaded";

        console.log("Model berhasil dimuat:", animal.name);

        if (activeTarget === index) {
            setStatus(animal.name + " berhasil ditampilkan!");
        }

    });

    model.addEventListener("model-error", function (event) {

        modelStates[index] = "error";

        console.error("Model gagal dimuat:", event.detail);

        if (activeTarget === index) {
            setStatus(
                "Model " + animal.name + " gagal dimuat. Periksa file GLB."
            );
        }

    });

    target.appendChild(model);

}


// ========================================
// 12. MARKER DITEMUKAN
// ========================================

function showAnimal(index) {

    const animal = animals[index];

    if (!animal) {
        return;
    }

    activeTarget = index;

    animalName.textContent = animal.name;
    animalDescription.textContent = animal.description;

    console.log("Marker ditemukan:", animal.name);

    loadAnimalModel(index);

}


// ========================================
// 13. MARKER HILANG
// ========================================

function resetAnimal(index) {

    if (activeTarget !== index) {
        return;
    }

    activeTarget = null;

    animalName.textContent = "Belum ada hewan terdeteksi";

    animalDescription.textContent =
        "Arahkan kamera ke kartu Komodo, Orangutan, atau Badak Jawa.";

    setStatus(
        "Arahkan kamera ke kartu edukasi."
    );

}


// ========================================
// 14. JALANKAN SETELAH SCENE SIAP
// ========================================

if (scene.hasLoaded) {

    initializeAR();

} else {

    scene.addEventListener(
        "loaded",
        initializeAR,
        { once: true }
    );

}

console.log("AR JavaScript berhasil dimuat.");
const animals = {
    0: {
        name: "Komodo",
        description:
            "Komodo merupakan kadal terbesar di dunia " +
            "yang hidup secara alami di Indonesia.",
        model: "../models/komodo.glb"
    },

    1: {
        name: "Orangutan",
        description:
            "Orangutan merupakan primata yang hidup " +
            "di hutan Sumatra dan Kalimantan.",
        model: "../models/orangutan.glb"
    },

    2: {
        name: "Badak Jawa",
        description:
            "Badak Jawa merupakan salah satu spesies " +
            "badak paling langka di dunia.",
        model: "../models/badak-jawa.glb"
    }
};

const statusText = document.getElementById("status");
const animalName = document.getElementById("animal-name");
const animalDescription =
    document.getElementById("animal-description");

const scene = document.querySelector("a-scene");

const loadedModels = {};
let activeTarget = null;


// ======================================
// TAMPILKAN INFORMASI HEWAN
// ======================================

function showAnimal(index) {

    const animal = animals[index];

    if (!animal) return;

    activeTarget = index;

    statusText.textContent =
        "Marker terdeteksi. Memuat model 3D...";

    animalName.textContent = animal.name;

    animalDescription.textContent =
        animal.description;

    loadAnimalModel(index);
}


// ======================================
// MEMUAT MODEL SESUAI MARKER
// ======================================

function loadAnimalModel(index) {

    const animal = animals[index];

    const target = document.getElementById(
        [
            "target-komodo",
            "target-orangutan",
            "target-badak"
        ][index]
    );

    if (!animal || !target) return;

    // Model sudah pernah dimuat
    if (loadedModels[index]) {

        if (activeTarget === index) {
            statusText.textContent =
                "Hewan berhasil ditampilkan!";
        }

        return;
    }

    // Mencegah proses pemuatan ganda
    loadedModels[index] = "loading";

    const model = document.createElement("a-gltf-model");

    model.setAttribute("src", animal.model);
    model.setAttribute("position", "0 0 0.1");
    model.setAttribute("rotation", "0 0 0");
    model.setAttribute("scale", "0.3 0.3 0.3");

    model.addEventListener("model-loaded", () => {

        loadedModels[index] = model;

        if (activeTarget === index) {
            statusText.textContent =
                "Hewan berhasil ditampilkan!";
        }

    });

    model.addEventListener("model-error", () => {

        loadedModels[index] = null;

        if (activeTarget === index) {
            statusText.textContent =
                "Gagal memuat model 3D. Periksa koneksi internet.";
        }

    });

    target.appendChild(model);
}


// ======================================
// RESET INFORMASI
// ======================================

function resetAnimal(index) {

    if (activeTarget !== index) return;

    activeTarget = null;

    statusText.textContent =
        "Arahkan kamera ke kartu edukasi.";

    animalName.textContent =
        "Belum ada hewan terdeteksi";

    animalDescription.textContent =
        "Pindai kartu Komodo, Orangutan, atau Badak Jawa.";
}


// ======================================
// EVENT KAMERA DAN AR
// ======================================

scene.addEventListener("arReady", () => {

    statusText.textContent =
        "Kamera siap. Arahkan ke kartu edukasi.";

});

scene.addEventListener("arError", () => {

    statusText.textContent =
        "AR gagal dimulai. Periksa izin kamera dan koneksi.";

});


// ======================================
// EVENT DETEKSI MARKER
// ======================================

const targetIds = [
    "target-komodo",
    "target-orangutan",
    "target-badak"
];

targetIds.forEach((id, index) => {

    const target = document.getElementById(id);

    target.addEventListener("targetFound", () => {
        showAnimal(index);
    });

    target.addEventListener("targetLost", () => {
        resetAnimal(index);
    });

});
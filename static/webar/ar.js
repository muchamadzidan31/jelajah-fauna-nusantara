// Informasi fauna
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

const targetIds = [
    "target-komodo",
    "target-orangutan",
    "target-badak"
];

const statusText = document.getElementById("status");
const animalName = document.getElementById("animal-name");
const animalDescription = document.getElementById("animal-description");
const scene = document.querySelector("a-scene");

const modelStates = {};
let activeTarget = null;

function updateAnimalInfo(index) {
    const animal = animals[index];

    animalName.textContent = animal.name;
    animalDescription.textContent = animal.description;
}

function loadAnimalModel(index) {
    const animal = animals[index];
    const target = document.getElementById(targetIds[index]);

    if (!animal || !target) return;

    // Model sudah selesai dimuat
    if (modelStates[index] === "loaded") {
        statusText.textContent = "Hewan berhasil ditampilkan!";
        return;
    }

    // Model sedang dimuat
    if (modelStates[index] === "loading") {
        statusText.textContent = "Model 3D sedang dimuat...";
        return;
    }

    modelStates[index] = "loading";
    statusText.textContent = "Sedang memuat model 3D...";

    const model = document.createElement("a-gltf-model");

    model.setAttribute("src", animal.model);
    model.setAttribute("position", "0 0 0.1");
    model.setAttribute("rotation", "0 0 0");
    model.setAttribute("scale", "0.3 0.3 0.3");

    model.addEventListener("model-loaded", function () {
        modelStates[index] = "loaded";

        if (activeTarget === index) {
            statusText.textContent = "Hewan berhasil ditampilkan!";
        }
    });

    model.addEventListener("model-error", function () {
        modelStates[index] = "error";

        if (activeTarget === index) {
            statusText.textContent =
                "Gagal memuat model. Periksa koneksi internet.";
        }
    });

    target.appendChild(model);
}

function showAnimal(index) {
    if (!animals[index]) return;

    activeTarget = index;

    updateAnimalInfo(index);
    loadAnimalModel(index);
}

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

// Status AR
scene.addEventListener("arReady", function () {
    statusText.textContent =
        "Kamera siap. Arahkan ke kartu edukasi.";
});

scene.addEventListener("arError", function () {
    statusText.textContent =
        "AR gagal dimulai. Periksa izin kamera.";
});

// Deteksi marker
targetIds.forEach(function (id, index) {
    const target = document.getElementById(id);

    target.addEventListener("targetFound", function () {
        showAnimal(index);
    });

    target.addEventListener("targetLost", function () {
        resetAnimal(index);
    });
});
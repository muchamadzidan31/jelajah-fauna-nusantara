const animals = {
    0: {
        name: "Komodo",
        description:
            "Komodo merupakan kadal terbesar di dunia " +
            "yang hidup secara alami di Indonesia."
    },

    1: {
        name: "Orangutan",
        description:
            "Orangutan merupakan primata yang hidup " +
            "di hutan Sumatra dan Kalimantan."
    },

    2: {
        name: "Badak Jawa",
        description:
            "Badak Jawa merupakan salah satu spesies " +
            "badak paling langka di dunia."
    }
};

const statusText = document.getElementById("status");
const animalName = document.getElementById("animal-name");
const animalDescription =
    document.getElementById("animal-description");

function showAnimal(index) {

    const animal = animals[index];

    if (!animal) {
        return;
    }

    statusText.textContent =
        "Hewan berhasil terdeteksi!";

    animalName.textContent =
        animal.name;

    animalDescription.textContent =
        animal.description;
}

function resetAnimal() {

    statusText.textContent =
        "Arahkan kamera ke kartu edukasi.";

    animalName.textContent =
        "Belum ada hewan terdeteksi";

    animalDescription.textContent =
        "Pindai kartu Komodo, Orangutan, atau Badak Jawa.";
}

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
        resetAnimal();
    });

});
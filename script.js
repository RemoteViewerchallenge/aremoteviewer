// Initialize the map
const map = L.map('map').setView([0, 0], 2);

// Add the tile layer
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
}).addTo(map);

// Get UI elements
const coordinatesDisplay = document.getElementById('coordinates-display');
const quizContainer = document.getElementById('quiz-container');
const submitButton = document.getElementById('submit-button');

let currentMission;

function startMission(mission) {
    currentMission = mission;

    // Display coordinates
    coordinatesDisplay.innerHTML = `<h2>Target Coordinates: ${mission.coordinates[0]}, ${mission.coordinates[1]}</h2>`;

    // Display quiz
    quizContainer.innerHTML = '';
    mission.quiz.forEach((q, index) => {
        const questionElement = document.createElement('div');
        questionElement.innerHTML = `<p>${q.question}</p>`;

        const answersElement = document.createElement('div');
        for (const key in q.answers) {
            const label = q.answers[key];
            answersElement.innerHTML += `
                <input type="radio" id="q${index}_${key}" name="q${index}" value="${key}">
                <label for="q${index}_${key}">${label}</label><br>
            `;
        }

        questionElement.appendChild(answersElement);
        quizContainer.appendChild(questionElement);
    });

    submitButton.style.display = 'block';
}

// Start the first mission
startMission(missions[0]);

submitButton.addEventListener('click', () => {
    // Score the quiz
    let score = 0;
    currentMission.quiz.forEach((q, index) => {
        const selectedAnswer = document.querySelector(`input[name="q${index}"]:checked`);
        if (selectedAnswer && selectedAnswer.value === q.correctAnswer) {
            score++;
        }
    });

    const totalQuestions = currentMission.quiz.length;
    alert(`You scored ${score} out of ${totalQuestions}!`);

    // Reveal the location
    map.flyTo(currentMission.coordinates, 15, {
        animate: true,
        duration: 5 // seconds
    });

    // Add a marker at the location
    L.marker(currentMission.coordinates).addTo(map)
        .bindPopup(currentMission.title)
        .openPopup();

    // Hide the quiz
    document.getElementById('ui-container').style.display = 'none';
});

console.log("Game script loaded");
// Quiz questions data
const quizQuestions = [
  {
    question: "Which sport uses a shuttlecock?",
    options: ["Badminton", "Tennis", "Squash", "Cricket", "Hockey"],
    correct: 0,
  },
  {
    question: "How many players are on a basketball team on the court?",
    options: ["4", "5", "6", "7", "8"],
    correct: 1,
  },
  {
    question: "In which sport would you perform a slam dunk?",
    options: ["Volleyball", "Tennis", "Basketball", "Handball", "Rugby"],
    correct: 2,
  },
  {
    question:
      "What is the maximum number of players on a soccer/football field per team?",
    options: ["9", "10", "11", "12", "13"],
    correct: 2,
  },
  {
    question: "Which sport is played at Wimbledon?",
    options: ["Cricket", "Tennis", "Golf", "Badminton", "Squash"],
    correct: 1,
  },
  {
    question: "How many points is a touchdown worth in American football?",
    options: ["3", "5", "6", "7", "8"],
    correct: 2,
  },
  {
    question: "In which sport do you use a puck?",
    options: ["Field Hockey", "Ice Hockey", "Lacrosse", "Polo", "Curling"],
    correct: 1,
  },
  {
    question: "What is the national sport of Japan?",
    options: ["Karate", "Judo", "Sumo Wrestling", "Kendo", "Aikido"],
    correct: 2,
  },
  {
    question: "How many holes are there in a standard round of golf?",
    options: ["9", "12", "15", "18", "21"],
    correct: 3,
  },
  {
    question: "In which sport would you find a pommel horse?",
    options: ["Equestrian", "Gymnastics", "Polo", "Athletics", "Wrestling"],
    correct: 1,
  },
];

// Game state variables
let currentQuestionIndex = 0;
let score = 0;
let selectedAnswer = null;

// DOM elements
const questionText = document.getElementById("question-text");
const optionsContainer = document.getElementById("options-container");
const nextBtn = document.getElementById("next-btn");
const currentQuestionSpan = document.getElementById("current-question");
const totalQuestionsSpan = document.getElementById("total-questions");
const scoreSpan = document.getElementById("score");
const quizContainer = document.getElementById("quiz-container");
const resultContainer = document.getElementById("result-container");
const finalScoreSpan = document.getElementById("final-score");
const finalTotalSpan = document.getElementById("final-total");
const percentageSpan = document.getElementById("percentage");
const restartBtn = document.getElementById("restart-btn");

// Initialize quiz
function initQuiz() {
  currentQuestionIndex = 0;
  score = 0;
  selectedAnswer = null;
  totalQuestionsSpan.textContent = quizQuestions.length;
  scoreSpan.textContent = score;
  quizContainer.style.display = "block";
  resultContainer.style.display = "none";
  loadQuestion();
}

// Load current question
function loadQuestion() {
  const currentQuestion = quizQuestions[currentQuestionIndex];
  questionText.textContent = currentQuestion.question;
  currentQuestionSpan.textContent = currentQuestionIndex + 1;
  selectedAnswer = null;
  nextBtn.style.display = "none";

  // Clear previous options
  optionsContainer.innerHTML = "";

  // Create option buttons
  currentQuestion.options.forEach((option, index) => {
    const optionDiv = document.createElement("div");
    optionDiv.classList.add("option");
    optionDiv.textContent = option;
    optionDiv.addEventListener("click", () => selectOption(index));
    optionsContainer.appendChild(optionDiv);
  });
}

// Handle option selection
function selectOption(index) {
  if (selectedAnswer !== null) return; // Already answered

  selectedAnswer = index;
  const currentQuestion = quizQuestions[currentQuestionIndex];
  const options = document.querySelectorAll(".option");

  // Disable all options
  options.forEach((option) => {
    option.classList.add("disabled");
  });

  // Mark correct and incorrect answers
  options[currentQuestion.correct].classList.add("correct");

  if (index === currentQuestion.correct) {
    score++;
    scoreSpan.textContent = score;
  } else {
    options[index].classList.add("incorrect");
  }

  // Show next button
  nextBtn.style.display = "block";
}

// Move to next question
function nextQuestion() {
  currentQuestionIndex++;

  if (currentQuestionIndex < quizQuestions.length) {
    loadQuestion();
  } else {
    showResults();
  }
}

// Show final results
function showResults() {
  quizContainer.style.display = "none";
  resultContainer.style.display = "block";

  finalScoreSpan.textContent = score;
  finalTotalSpan.textContent = quizQuestions.length;

  const percentage = Math.round((score / quizQuestions.length) * 100);
  percentageSpan.textContent = percentage;

  // Change percentage color based on score
  const percentageElement = document.querySelector(".percentage span");
  if (percentage >= 80) {
    percentageElement.style.color = "#28a745";
  } else if (percentage >= 60) {
    percentageElement.style.color = "#ffc107";
  } else {
    percentageElement.style.color = "#dc3545";
  }
}

// Restart quiz
function restartQuiz() {
  initQuiz();
}

// Event listeners
nextBtn.addEventListener("click", nextQuestion);
restartBtn.addEventListener("click", restartQuiz);

// Start the quiz when page loads
initQuiz();

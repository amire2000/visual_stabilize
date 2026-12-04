function bindQuizzes() {
  document.querySelectorAll(".quiz:not([data-quiz-bound])").forEach((quiz) => {
    quiz.dataset.quizBound = "true";
    quiz.querySelector(".quiz-check").addEventListener("click", () => {
      const answer = quiz.querySelector("input:checked");
      const result = quiz.querySelector(".quiz-result");
      quiz.querySelectorAll(".quiz-option-correct").forEach((option) => {
        option.classList.remove("quiz-option-correct");
      });
      if (!answer) {
        result.textContent = "Choose an answer first.";
        return;
      }
      if (answer.value !== quiz.dataset.answer) {
        result.textContent = "Try again.";
        return;
      }
      answer.closest(".quiz-option").classList.add("quiz-option-correct");
      result.textContent = `✓ Correct. ${quiz.dataset.explanation}`;
    });
  });
}

if (typeof document$ === "undefined") bindQuizzes();
else document$.subscribe(bindQuizzes);

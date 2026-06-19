let currentQuestions = [];
let userAnswers = {};
let quizSubmitted = false;

async function initQuizPage() {
  const params = new URLSearchParams(window.location.search);
  const moduleId = params.get('moduleId');
  const title = params.get('title') ? decodeURIComponent(params.get('title')) : 'Quiz';

  const titleEl = document.getElementById('quiz-title');
  const container = document.getElementById('quiz-container');
  const loadingEl = document.getElementById('quiz-loading');
  const submitBtn = document.getElementById('submit-quiz');

  if (!moduleId) { window.location.href = '/pages/cours.html'; return; }
  if (titleEl) titleEl.textContent = title;

  try {
    const data = await quizAPI.get(moduleId);
    currentQuestions = data.questions;

    if (loadingEl) loadingEl.style.display = 'none';
    if (container) renderQuestions(container, currentQuestions);
    if (submitBtn) submitBtn.style.display = 'block';

  } catch (e) {
    if (loadingEl) loadingEl.innerHTML = '<div class="alert alert-danger">Erreur de génération du quiz. Réessayez.</div>';
    console.error(e);
  }

  submitBtn?.addEventListener('click', submitQuiz);
}

function renderQuestions(container, questions) {
  container.innerHTML = questions.map((q, idx) => `
    <div class="quiz-question mb-4" id="q-block-${q.id}">
      <div class="fw-600 mb-3">
        <span class="badge bg-primary me-2">${idx + 1}</span>${q.question}
      </div>
      <div class="options">
        ${q.options.map(opt => `
          <div class="quiz-option" data-qid="${q.id}" data-label="${opt.label}" onclick="selectOption(this)">
            <span class="fw-600 text-primary">${opt.label}.</span> ${opt.text}
          </div>
        `).join('')}
      </div>
      <div id="feedback-${q.id}" class="quiz-feedback" style="display:none"></div>
    </div>
  `).join('');
}

function selectOption(el) {
  if (quizSubmitted) return;
  const qid = el.dataset.qid;
  const label = el.dataset.label;

  // Deselect siblings
  el.closest('.options').querySelectorAll('.quiz-option').forEach(o => o.classList.remove('selected'));
  el.classList.add('selected');
  userAnswers[qid] = label;
}

async function submitQuiz() {
  const unanswered = currentQuestions.filter(q => !userAnswers[q.id]);
  if (unanswered.length) {
    alert(`Veuillez répondre à toutes les questions (${unanswered.length} restante(s)).`);
    return;
  }

  const btn = document.getElementById('submit-quiz');
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span> Correction en cours…';

  const answers = Object.entries(userAnswers).map(([question_id, answer]) => ({ question_id, answer }));

  try {
    const params = new URLSearchParams(window.location.search);
    const moduleId = params.get('moduleId');

    const result = await quizAPI.submit({
      module_id: moduleId,
      questions: currentQuestions,
      answers,
    });

    quizSubmitted = true;
    showResults(result);
    btn.style.display = 'none';

  } catch (e) {
    alert('Erreur lors de la soumission: ' + (e.detail || 'Réessayez'));
    btn.disabled = false;
    btn.textContent = 'Soumettre le quiz';
  }
}

function showResults(result) {
  // Apply per-question feedback
  result.details.forEach(d => {
    const block = document.getElementById(`q-block-${d.question_id}`);
    if (!block) return;

    const selectedOpt = block.querySelector(`.quiz-option.selected`);
    const correctOpt = currentQuestions.find(q => q.id === d.question_id)?.correct_answer;

    block.querySelectorAll('.quiz-option').forEach(opt => {
      opt.style.pointerEvents = 'none';
      if (opt.dataset.label === correctOpt) opt.classList.add('correct');
      else if (opt.classList.contains('selected') && !d.correct) opt.classList.add('wrong');
    });

    const fb = document.getElementById(`feedback-${d.question_id}`);
    if (fb) {
      fb.textContent = d.feedback;
      fb.className = `quiz-feedback ${d.correct ? 'correct' : 'wrong'}`;
      fb.style.display = 'block';
    }
  });

  // Show score card
  const scoreEl = document.getElementById('score-card');
  if (scoreEl) {
    const pct = result.score;
    const color = pct >= 80 ? 'success' : pct >= 50 ? 'warning' : 'danger';
    scoreEl.innerHTML = `
      <div class="card text-center p-4">
        <div class="display-4 fw-700 text-${color}">${pct.toFixed(0)}%</div>
        <div class="fs-5 mt-1">${result.correct_answers}/${result.total_questions} bonnes réponses</div>
        <div class="mt-3 text-muted">${pct >= 80 ? '🎉 Excellent travail !' : pct >= 50 ? '👍 Bon effort, continuez !' : '📚 Révisez ce module et réessayez.'}</div>
        <a href="/pages/cours.html" class="btn btn-primary mt-3">Retour aux cours</a>
      </div>`;
    scoreEl.style.display = 'block';
    scoreEl.scrollIntoView({ behavior: 'smooth' });
  }
}

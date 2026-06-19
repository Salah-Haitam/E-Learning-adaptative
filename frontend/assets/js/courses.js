function domainIcon(domain) {
  const icons = {
    'data science': 'fa-chart-bar',
    'machine learning': 'fa-brain',
    'programmation': 'fa-code',
    'mathématiques': 'fa-square-root-alt',
    'web': 'fa-globe',
    'default': 'fa-book',
  };
  const key = Object.keys(icons).find(k => domain?.toLowerCase().includes(k)) || 'default';
  return icons[key];
}

// difficulty was removed from the UI: content is adapted dynamically per learner.
function difficultyBadge() { return ''; }

// ── Courses list page ─────────────────────────────────
async function initCoursesPage() {
  const grid = document.getElementById('courses-grid');
  const search = document.getElementById('search-input');
  const filterDiff = document.getElementById('filter-difficulty');
  if (!grid) return;

  let allCourses = [];
  let allProgress = {};

  try {
    [allCourses, allProgress] = await Promise.all([
      coursesAPI.list(),
      progressAPI.all().catch(() => []),
    ]);
  } catch (e) {
    grid.innerHTML = '<p class="text-muted">Erreur de chargement des cours.</p>';
    return;
  }

  const progressMap = {};
  (allProgress || []).forEach(p => { progressMap[p.course_id] = p; });

  function render(courses) {
    if (!courses.length) {
      grid.innerHTML = '<p class="text-muted">Aucun cours trouvé.</p>';
      return;
    }
    grid.innerHTML = courses.map(c => {
      const p = progressMap[c.id];
      return `
        <a class="course-card" href="/pages/cours_detail.html?id=${c.id}">
          <div class="thumb"><i class="fas ${domainIcon(c.domain)}"></i></div>
          <div class="body">
            <h6>${c.title}</h6>
            <p class="mb-2">${c.description?.slice(0, 80)}${c.description?.length > 80 ? '…' : ''}</p>
            ${c.domain ? `<span class="badge bg-light text-dark border"><i class="fas fa-tag me-1"></i>${c.domain}</span>` : ''}
            ${p ? `<div class="mt-2"><div class="progress"><div class="progress-bar" style="width:${completionPct(p)}%"></div></div><small class="text-muted">${completionPct(p)}% complété</small></div>` : ''}
          </div>
        </a>`;
    }).join('');
  }

  function completionPct(p) {
    if (!p) return 0;
    // We don't know total modules here easily, just show visual
    return Math.min(100, (p.completed_modules?.length || 0) * 20);
  }

  function applyFilters() {
    const q = search?.value.toLowerCase() || '';
    render(allCourses.filter(c =>
      !q || c.title.toLowerCase().includes(q) || c.domain?.toLowerCase().includes(q)
    ));
  }

  render(allCourses);
  search?.addEventListener('input', applyFilters);
}

// ── Course detail page ────────────────────────────────
const PASS_THRESHOLD = 70;  // % needed to validate a module

async function initCourseDetailPage() {
  const params = new URLSearchParams(window.location.search);
  const courseId = params.get('id');
  if (!courseId) { window.location.href = '/pages/cours.html'; return; }

  const titleEl = document.getElementById('course-title');
  const descEl = document.getElementById('course-desc');
  const weeksContainer = document.getElementById('weeks-container');
  const progressBar = document.getElementById('progress-bar');
  const progressTxt = document.getElementById('progress-txt');
  const completionBanner = document.getElementById('course-complete-banner');

  try {
    const [course, modules, progress, allQuizScores, adaptive] = await Promise.all([
      coursesAPI.get(courseId),
      coursesAPI.modules(courseId),
      progressAPI.course(courseId).catch(() => ({})),
      progressAPI.quizScores(courseId).catch(() => ({})),
      coursesAPI.adaptive(courseId).catch(() => null),
    ]);

    if (titleEl) titleEl.textContent = course.title;
    if (descEl) descEl.textContent = course.description;

    const completed = progress?.completed_modules || [];
    const scoresByModule = allQuizScores || {};

    const currentUser = JSON.parse(localStorage.getItem('user') || 'null');
    const canEdit = currentUser && (currentUser.role === 'formateur' || currentUser.role === 'admin');
    const isStudent = currentUser?.role === 'apprenant';

    // Store modules globally for openModule handler
    window.__MODULES_MAP = window.__MODULES_MAP || {};
    window.__CURRENT_COURSE_ID = courseId;
    modules.forEach(m => { window.__MODULES_MAP[m.id] = m; });

    // Group modules by week
    const byWeek = {};
    modules.forEach(m => {
      const w = m.week || 1;
      (byWeek[w] = byWeek[w] || []).push(m);
    });
    const allWeeks = Object.keys(byWeek).map(Number).sort((a, b) => a - b);
    const effectiveWeeksSet = new Set(adaptive?.effective_weeks || allWeeks);
    const skippedWeeks = adaptive?.skipped_weeks || [];
    const learnerLevel = adaptive?.learner_level || 'debutant';
    // Apprenants see only effective weeks; formateurs / admins see everything.
    const weeks = isStudent ? allWeeks.filter(w => effectiveWeeksSet.has(w)) : allWeeks;

    // Adaptive banner (apprenant only)
    renderAdaptiveBanner(isStudent, learnerLevel, allWeeks, skippedWeeks);

    // Compute which weeks are validated (all modules passed)
    function isModulePassed(m) {
      const score = scoresByModule[m.id];
      return score !== undefined && score >= PASS_THRESHOLD;
    }
    const weekValidated = {};
    weeks.forEach(w => {
      weekValidated[w] = byWeek[w].every(isModulePassed);
    });

    // Compute progress over the EFFECTIVE modules only (apprenant) — full set otherwise
    const trackedModules = isStudent
      ? modules.filter(m => effectiveWeeksSet.has(m.week || 1))
      : modules;
    const passedModules = trackedModules.filter(isModulePassed).length;
    const totalModules = trackedModules.length;
    const pct = totalModules ? Math.round(passedModules / totalModules * 100) : 0;
    if (progressBar) progressBar.style.width = pct + '%';
    if (progressTxt) progressTxt.textContent = `${pct}% validé (${passedModules}/${totalModules} modules)`;

    const courseFullyComplete = weeks.length > 0 && weeks.every(w => weekValidated[w]);
    if (completionBanner) {
      completionBanner.style.display = courseFullyComplete ? 'block' : 'none';
      if (courseFullyComplete && isStudent) renderCertificateButton(completionBanner, courseId);
    }

    if (!weeksContainer) return;

    const weeksHtml = weeks.map((w, idx) => {
      // Lock rule: a week is locked for students if any previous week isn't validated yet.
      // Formateurs/admins always see everything unlocked (so they can manage content).
      const previousValidated = weeks.slice(0, idx).every(pw => weekValidated[pw]);
      const locked = isStudent && idx > 0 && !previousValidated;

      const weekModules = byWeek[w].sort((a, b) => (a.order || 0) - (b.order || 0));
      const totalMin = weekModules.reduce((s, m) => s + (m.estimated_minutes || 0), 0);
      const passedInWeek = weekModules.filter(isModulePassed).length;
      const weekDone = weekValidated[w];

      const headerBadge = weekDone
        ? '<span class="badge bg-success ms-2"><i class="fas fa-check me-1"></i>Validée</span>'
        : locked
          ? '<span class="badge bg-secondary ms-2"><i class="fas fa-lock me-1"></i>Verrouillée</span>'
          : '<span class="badge bg-primary ms-2">En cours</span>';

      const moduleRows = weekModules.map((m, i) => {
        const passed = isModulePassed(m);
        const score = scoresByModule[m.id];
        const hasPdf = !!m.pdf_url;
        const pdfBadge = hasPdf ? `<i class="fas fa-file-pdf text-danger ms-2" title="${escapeHtml(m.pdf_filename || 'PDF')}"></i>` : '';
        const scoreBadge = score !== undefined
          ? `<span class="badge ${passed ? 'bg-success' : 'bg-warning text-dark'} ms-2">${Math.round(score)}%</span>`
          : '';

        const disabledAttr = locked ? 'disabled' : '';
        const lockedHint = locked ? 'title="Validez la semaine précédente pour débloquer"' : '';

        const viewBtn = locked
          ? `<button class="btn btn-sm btn-outline-secondary" disabled ${lockedHint}><i class="fas fa-lock"></i></button>`
          : `<button class="btn btn-sm btn-outline-primary" onclick="openModule('${m.id}')">Voir</button>`;
        const quizBtn = locked
          ? `<button class="btn btn-sm btn-outline-secondary" disabled ${lockedHint}>Quiz</button>`
          : `<a href="/pages/quiz.html?moduleId=${m.id}&title=${encodeURIComponent(m.title)}" class="btn btn-sm btn-outline-secondary">Quiz</a>`;

        const editBtns = canEdit ? `
          <button class="btn btn-sm btn-outline-success" onclick="triggerPdfUpload('${courseId}','${m.id}')" title="${hasPdf ? 'Remplacer le PDF' : 'Importer un PDF'}"><i class="fas fa-${hasPdf ? 'sync' : 'upload'}"></i></button>
          ${hasPdf ? `<button class="btn btn-sm btn-outline-danger" onclick="removePdf('${courseId}','${m.id}')" title="Supprimer le PDF"><i class="fas fa-trash"></i></button>` : ''}` : '';

        return `
          <div class="module-item ${passed ? 'completed' : ''}" style="${locked ? 'opacity:.55' : ''}">
            <div class="icon"><i class="fas ${passed ? 'fa-check-circle text-success' : (locked ? 'fa-lock' : 'fa-play-circle')}"></i></div>
            <div class="flex-grow-1">
              <div class="fw-500">${i + 1}. ${escapeHtml(m.title)}${pdfBadge}${scoreBadge}</div>
              <small class="text-muted">
                <i class="fas fa-clock"></i> ${m.estimated_minutes || 30} min
                ${m.pdf_filename ? ` <span class="ms-2"><i class="fas fa-paperclip"></i> ${escapeHtml(m.pdf_filename)}</span>` : ''}
              </small>
            </div>
            <div class="d-flex gap-2 flex-wrap">
              ${viewBtn}
              ${quizBtn}
              ${editBtns}
            </div>
          </div>`;
      }).join('');

      const lockClass = locked ? 'opacity:.6' : '';
      return `
        <div class="card" style="${lockClass}">
          <div class="d-flex justify-content-between align-items-center mb-2">
            <h6 class="fw-600 mb-0">
              <i class="fas fa-${weekDone ? 'check-circle text-success' : (locked ? 'lock text-secondary' : 'calendar-week text-primary')} me-2"></i>
              Semaine ${w}
              ${headerBadge}
            </h6>
            <small class="text-muted">
              <i class="fas fa-clock"></i> ${totalMin} min · ${passedInWeek}/${weekModules.length} modules validés
            </small>
          </div>
          <div class="d-flex flex-column gap-2">
            ${moduleRows}
          </div>
        </div>`;
    }).join('');

    weeksContainer.innerHTML = weeks.length
      ? weeksHtml
      : '<p class="text-muted">Aucun module pour le moment. Le formateur peut en ajouter via le bouton ci-dessous.</p>';

  } catch (e) {
    console.error(e);
    if (titleEl) titleEl.textContent = 'Erreur de chargement';
  }
}

// Trigger hidden file input for a specific module
function triggerPdfUpload(courseId, moduleId) {
  let input = document.getElementById('pdf-upload-input');
  if (!input) {
    input = document.createElement('input');
    input.type = 'file';
    input.accept = 'application/pdf';
    input.id = 'pdf-upload-input';
    input.style.display = 'none';
    document.body.appendChild(input);
  }
  input.onchange = async () => {
    const file = input.files[0];
    if (!file) return;
    if (file.size > 20 * 1024 * 1024) { alert('Fichier trop volumineux (max 20 MB)'); return; }
    try {
      await coursesAPI.uploadPdf(courseId, moduleId, file);
      input.value = '';
      initCourseDetailPage();
    } catch (e) {
      alert('Erreur upload : ' + (e.detail || 'inconnue'));
    }
  };
  input.click();
}

async function removePdf(courseId, moduleId) {
  if (!confirm('Supprimer le PDF de ce module ?')) return;
  try {
    await coursesAPI.deletePdf(courseId, moduleId);
    initCourseDetailPage();
  } catch (e) {
    alert('Erreur : ' + (e.detail || 'suppression échouée'));
  }
}

function escapeHtml(s) {
  if (!s) return '';
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function renderMarkdownLite(text) {
  // Minimal markdown → HTML : headers, bold, italic, inline code, bullets, paragraphs
  if (!text) return '';
  let html = escapeHtml(text);
  html = html.replace(/^### (.+)$/gm, '<h6 class="fw-600 mt-3 mb-2">$1</h6>');
  html = html.replace(/^## (.+)$/gm, '<h5 class="fw-600 mt-3 mb-2">$1</h5>');
  html = html.replace(/^# (.+)$/gm, '<h4 class="fw-600 mt-3 mb-2">$1</h4>');
  html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');
  html = html.replace(/`([^`]+)`/g, '<code>$1</code>');

  // Bullets: lines starting with - or *
  const lines = html.split('\n');
  const out = [];
  let inList = false;
  for (const line of lines) {
    const bullet = line.match(/^\s*[-*]\s+(.+)$/);
    if (bullet) {
      if (!inList) { out.push('<ul class="mb-2">'); inList = true; }
      out.push(`<li>${bullet[1]}</li>`);
    } else {
      if (inList) { out.push('</ul>'); inList = false; }
      if (line.trim()) out.push(`<p class="mb-2">${line}</p>`);
    }
  }
  if (inList) out.push('</ul>');
  return out.join('\n');
}

function levelBadge(level) {
  const map = { debutant: 'bg-success', intermediaire: 'bg-primary', avance: 'bg-purple text-white' };
  const cls = map[level] || 'bg-secondary';
  return `<span class="badge ${cls}" style="${level === 'avance' ? 'background:#7c3aed' : ''}">${level}</span>`;
}

async function openModule(moduleId) {
  const modal = document.getElementById('module-modal');
  const modalTitle = document.getElementById('modal-title');
  const modalContent = document.getElementById('modal-content');
  const m = window.__MODULES_MAP?.[moduleId];
  const courseId = window.__CURRENT_COURSE_ID;
  if (!modal || !m || !courseId) { console.error('openModule: missing data', { moduleId, m, courseId }); return; }

  modalTitle.textContent = m.title;

  const pdfLink = m.pdf_url
    ? `<a href="${coursesAPI.pdfUrl(courseId, moduleId)}" target="_blank" class="btn btn-sm btn-outline-primary"><i class="fas fa-file-pdf me-1"></i>Télécharger le PDF original</a>`
    : '';

  // Show loading state immediately
  modalContent.innerHTML = `
    <div class="d-flex justify-content-between align-items-start mb-3">
      <div>
        <strong><i class="fas fa-robot text-primary me-2"></i>Résumé adapté à votre niveau</strong>
        <div class="text-muted small mt-1">Généré par l'IA en fonction de votre maîtrise du domaine.</div>
      </div>
      ${pdfLink}
    </div>
    <div id="adaptive-summary-body" class="card" style="background:#f8fafc;border-left:3px solid #6366f1">
      <div class="d-flex align-items-center gap-2 text-muted">
        <span class="spinner" style="width:16px;height:16px;border-width:2px"></span>
        <span>L'IA prépare un résumé adapté à votre niveau…</span>
      </div>
    </div>`;

  const start = Date.now();
  const bsModal = new bootstrap.Modal(modal);
  bsModal.show();

  modal.addEventListener('hidden.bs.modal', () => {
    const elapsed = Math.round((Date.now() - start) / 1000);
    progressAPI.update({ course_id: courseId, module_id: moduleId, time_spent_seconds: elapsed }).catch(() => {});
  }, { once: true });

  // Fetch adaptive summary
  try {
    const data = await quizAPI.summary(moduleId);
    const body = document.getElementById('adaptive-summary-body');
    if (!body) return;  // modal closed before response
    body.innerHTML = `
      <div class="d-flex justify-content-between align-items-center mb-2">
        <small class="text-muted"><i class="fas fa-graduation-cap me-1"></i>Niveau détecté : ${levelBadge(data.user_level)}</small>
        <small class="text-muted"><i class="fas fa-robot me-1"></i>Claude Haiku 4.5</small>
      </div>
      <div class="adaptive-summary-content">${renderMarkdownLite(data.summary)}</div>`;
  } catch (e) {
    const body = document.getElementById('adaptive-summary-body');
    if (body) {
      const fallback = m.content ? `<details class="mt-2"><summary class="text-muted small">Voir le texte brut extrait du PDF</summary><div class="mt-2 small">${escapeHtml(m.content).replace(/\n/g, '<br>')}</div></details>` : '';
      body.innerHTML = `<p class="text-danger small mb-2"><i class="fas fa-exclamation-triangle me-1"></i>Impossible de générer le résumé adapté : ${escapeHtml(e.detail || 'erreur réseau')}</p>${fallback}`;
    }
  }
}

function renderAdaptiveBanner(isStudent, level, allWeeks, skippedWeeks) {
  const host = document.getElementById('weeks-container')?.parentElement;
  if (!host) return;
  let banner = document.getElementById('adaptive-banner');
  if (banner) banner.remove();
  if (!isStudent || !allWeeks.length) return;

  const labels = { debutant: 'Débutant', intermediaire: 'Intermédiaire', avance: 'Avancé' };
  const colors = { debutant: '#22c55e', intermediaire: '#3b82f6', avance: '#7c3aed' };
  const label = labels[level] || 'Débutant';
  const color = colors[level] || '#22c55e';

  const text = skippedWeeks.length
    ? `Parcours adapté : <strong>${allWeeks.length - skippedWeeks.length}/${allWeeks.length} semaines</strong> à suivre (semaines ${skippedWeeks.join(', ')} sautées car déjà maîtrisées à votre niveau).`
    : `Parcours complet : toutes les semaines sont prévues pour votre niveau.`;

  banner = document.createElement('div');
  banner.id = 'adaptive-banner';
  banner.className = 'card mb-3';
  banner.style.borderLeft = `4px solid ${color}`;
  banner.innerHTML = `
    <div class="d-flex align-items-center gap-3">
      <i class="fas fa-route" style="color:${color};font-size:1.4rem"></i>
      <div class="flex-grow-1">
        <div class="fw-600">Niveau détecté : <span style="color:${color}">${label}</span></div>
        <small class="text-muted">${text}</small>
      </div>
    </div>`;
  host.insertBefore(banner, host.firstChild);
}

async function renderCertificateButton(banner, courseId) {
  if (banner.querySelector('[data-cert-btn]')) return;  // already rendered
  const wrap = document.createElement('div');
  wrap.className = 'mt-3 d-flex gap-2 flex-wrap';
  wrap.innerHTML = `
    <button class="btn btn-warning" data-cert-btn onclick="issueCertificate('${courseId}')">
      <i class="fas fa-award me-2"></i>Obtenir mon certificat
    </button>`;
  banner.appendChild(wrap);
}

async function issueCertificate(courseId) {
  const btn = document.querySelector('[data-cert-btn]');
  if (btn) { btn.disabled = true; btn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Émission…'; }
  try {
    const cert = await coursesAPI.certificate(courseId);
    window.open(coursesAPI.certificatePdfUrl(courseId), '_blank');
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<i class="fas fa-download me-2"></i>Télécharger à nouveau (code ${cert.verification_code})`;
      btn.onclick = () => window.open(coursesAPI.certificatePdfUrl(courseId), '_blank');
    }
  } catch (e) {
    if (btn) { btn.disabled = false; btn.innerHTML = '<i class="fas fa-award me-2"></i>Obtenir mon certificat'; }
    alert(e.detail || 'Impossible de générer le certificat.');
  }
}

async function markModuleComplete(moduleId, courseId) {
  try {
    await progressAPI.update({ course_id: courseId, module_id: moduleId, completed: true, time_spent_seconds: 0 });
    location.reload();
  } catch (e) {
    alert('Erreur: ' + (e.detail || 'Impossible de marquer comme complété'));
  }
}

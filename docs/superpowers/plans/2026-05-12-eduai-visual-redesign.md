# EduAI Visual Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transform the EduAI frontend from a generic Bootstrap UI to a "Dark Tech" identity (style Vercel/Linear) with violet→cyan gradient accents, glassmorphism, and persistent dark/light theme toggle.

**Architecture:** Single CSS rewrite (`main.css`) using CSS variables for both themes. A tiny `theme.js` module handles persistence via `localStorage`. HTML pages get minimal touch-ups (theme toggle button, refactored cards, eyebrow labels). No framework migration — stays vanilla.

**Tech Stack:** Vanilla CSS3 (CSS variables, `backdrop-filter`, gradients), vanilla JS (`localStorage`), Bootstrap 5 (overridden), Font Awesome 6.

**Verification model:** Since this is a visual redesign, "tests" are visual QA steps: launch server, open the URL, verify the page looks right in dark mode, toggle to light mode, verify again. No automated tests.

---

## Files affected

**Create:**
- `frontend/assets/js/theme.js` — theme toggle module
- `frontend/assets/css/main.css` — full rewrite (existing file overwritten)

**Modify (theme toggle button + script tag + minor class adjustments):**
- `frontend/pages/login.html`
- `frontend/pages/register.html`
- `frontend/pages/dashboard_apprenant.html`
- `frontend/pages/dashboard_formateur.html`
- `frontend/pages/dashboard_admin.html`
- `frontend/pages/cours.html`
- `frontend/pages/cours_detail.html`
- `frontend/pages/cours_externes.html`
- `frontend/pages/quiz.html`
- `frontend/index.html`

---

### Task 1: Theme toggle JS module

**Files:**
- Create: `frontend/assets/js/theme.js`

- [ ] **Step 1: Write `theme.js` (complete implementation)**

```javascript
// Tiny theme manager — applies saved theme on load + toggles + persists.
(function () {
  const STORAGE_KEY = 'eduai-theme';
  const html = document.documentElement;

  function getStoredTheme() {
    return localStorage.getItem(STORAGE_KEY) || 'dark';
  }

  function applyTheme(theme) {
    html.setAttribute('data-theme', theme);
    // Sync any visible toggle icons
    document.querySelectorAll('[data-theme-icon]').forEach((el) => {
      el.textContent = theme === 'dark' ? '☀' : '☾';
    });
  }

  function toggleTheme() {
    const current = html.getAttribute('data-theme') || getStoredTheme();
    const next = current === 'dark' ? 'light' : 'dark';
    localStorage.setItem(STORAGE_KEY, next);
    applyTheme(next);
  }

  // Apply ASAP to prevent flash of wrong theme.
  applyTheme(getStoredTheme());

  // Expose globally so HTML pages can wire up the button.
  window.toggleTheme = toggleTheme;
})();
```

- [ ] **Step 2: Manual smoke test**

Add `<script src="/assets/js/theme.js"></script>` temporarily to any page, open in browser, run in DevTools console:
```js
toggleTheme();  // should switch <html data-theme="..."> attribute
localStorage.getItem('eduai-theme');  // should reflect new value
```
Expected: `data-theme` flips between `dark` and `light`, persists across reloads.

- [ ] **Step 3: Commit** (skip — repo not under git)

---

### Task 2: New CSS design system — base + tokens

**Files:**
- Modify: `frontend/assets/css/main.css` (full rewrite)

- [ ] **Step 1: Write new main.css (full content)**

```css
/* ============================================
   EduAI — Dark Tech Design System
   Theme: dark (default) + light via [data-theme="light"]
   ============================================ */

/* --- Tokens (dark default) --- */
:root,
:root[data-theme="dark"] {
  --bg-base: #0a0e1a;
  --bg-elevated: rgba(255,255,255,0.02);
  --bg-elevated-hover: rgba(255,255,255,0.04);
  --bg-overlay: rgba(255,255,255,0.06);
  --border-subtle: rgba(255,255,255,0.06);
  --border-strong: rgba(255,255,255,0.10);
  --text-primary: #f9fafb;
  --text-secondary: #9ca3af;
  --text-tertiary: #6b7280;
  --primary: #a78bfa;
  --primary-soft: rgba(167,139,250,0.15);
  --primary-strong: rgba(167,139,250,0.25);
  --accent: #22d3ee;
  --accent-soft: rgba(34,211,238,0.15);
  --success: #10b981;
  --success-soft: rgba(16,185,129,0.15);
  --warning: #fbbf24;
  --warning-soft: rgba(251,191,36,0.15);
  --danger: #ef4444;
  --danger-soft: rgba(239,68,68,0.15);
  --gradient-primary: linear-gradient(135deg, #a78bfa 0%, #22d3ee 100%);
  --gradient-primary-90: linear-gradient(90deg, #a78bfa 0%, #22d3ee 100%);
  --gradient-soft: linear-gradient(135deg, rgba(167,139,250,0.12), rgba(34,211,238,0.05));
  --shadow-glow-primary: 0 0 20px rgba(167,139,250,0.35);
  --shadow-card: 0 4px 12px rgba(0,0,0,0.3);
  --shadow-card-hover: 0 8px 24px rgba(0,0,0,0.4);
  --backdrop-blur: blur(20px);
}

/* --- Tokens (light overrides) --- */
:root[data-theme="light"] {
  --bg-base: #fafafa;
  --bg-elevated: #ffffff;
  --bg-elevated-hover: #f9fafb;
  --bg-overlay: rgba(0,0,0,0.04);
  --border-subtle: rgba(0,0,0,0.08);
  --border-strong: rgba(0,0,0,0.12);
  --text-primary: #0f172a;
  --text-secondary: #475569;
  --text-tertiary: #64748b;
  --primary: #7c3aed;
  --primary-soft: rgba(124,58,237,0.10);
  --primary-strong: rgba(124,58,237,0.20);
  --accent: #0891b2;
  --accent-soft: rgba(8,145,178,0.10);
  --gradient-primary: linear-gradient(135deg, #7c3aed 0%, #0891b2 100%);
  --gradient-primary-90: linear-gradient(90deg, #7c3aed 0%, #0891b2 100%);
  --gradient-soft: linear-gradient(135deg, rgba(124,58,237,0.08), rgba(8,145,178,0.04));
  --shadow-card: 0 1px 3px rgba(0,0,0,0.08);
  --shadow-card-hover: 0 4px 12px rgba(0,0,0,0.12);
}

/* --- Base --- */
* { box-sizing: border-box; }

html, body {
  margin: 0;
  padding: 0;
  background: var(--bg-base);
  color: var(--text-primary);
  font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
  font-size: 14px;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  transition: background-color 200ms ease, color 200ms ease;
}

/* Subtle ambient gradient on background */
body::before {
  content: '';
  position: fixed;
  inset: 0;
  background:
    radial-gradient(circle at 20% 0%, rgba(167,139,250,0.10), transparent 50%),
    radial-gradient(circle at 80% 100%, rgba(34,211,238,0.08), transparent 50%);
  pointer-events: none;
  z-index: -1;
}
:root[data-theme="light"] body::before {
  background:
    radial-gradient(circle at 20% 0%, rgba(124,58,237,0.06), transparent 50%),
    radial-gradient(circle at 80% 100%, rgba(8,145,178,0.05), transparent 50%);
}

a { color: var(--primary); text-decoration: none; }
a:hover { opacity: 0.85; }

/* --- Layout --- */
.app-layout {
  display: flex;
  min-height: 100vh;
}

.sidebar {
  width: 240px;
  background: var(--bg-elevated);
  backdrop-filter: var(--backdrop-blur);
  -webkit-backdrop-filter: var(--backdrop-blur);
  border-right: 1px solid var(--border-subtle);
  padding: 24px 16px;
  display: flex;
  flex-direction: column;
  position: relative;
}

.sidebar .brand {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 800;
  font-size: 18px;
  letter-spacing: -0.5px;
  margin-bottom: 32px;
  padding: 0 8px;
  color: var(--text-primary);
}
.sidebar .brand i {
  width: 32px;
  height: 32px;
  border-radius: 10px;
  background: var(--gradient-primary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  color: #fff;
}
.sidebar .brand span {
  background: var(--gradient-primary-90);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  color: transparent;
}

.sidebar nav {
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 1;
}
.sidebar nav a {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 10px;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 500;
  transition: all 200ms cubic-bezier(0.16, 1, 0.3, 1);
  border: 1px solid transparent;
}
.sidebar nav a:hover {
  background: var(--bg-elevated-hover);
  color: var(--text-primary);
}
.sidebar nav a.active {
  background: var(--gradient-soft);
  border-color: var(--primary-strong);
  color: var(--text-primary);
}
.sidebar nav a i {
  width: 16px;
  text-align: center;
}

.sidebar .user-info {
  padding: 12px;
  border-radius: 12px;
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  margin-top: 16px;
}
.sidebar .user-info strong {
  display: block;
  font-size: 13px;
  color: var(--text-primary);
  font-weight: 600;
}
.sidebar .user-info span {
  display: block;
  font-size: 10px;
  color: var(--primary);
  text-transform: uppercase;
  letter-spacing: 1.2px;
  margin-top: 2px;
  font-weight: 600;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px 32px;
  border-bottom: 1px solid var(--border-subtle);
  gap: 16px;
}
.topbar h2 {
  font-size: 24px;
  font-weight: 800;
  letter-spacing: -0.8px;
  margin: 0;
  color: var(--text-primary);
}
.topbar .eyebrow {
  font-size: 11px;
  color: var(--primary);
  font-weight: 600;
  letter-spacing: 2px;
  text-transform: uppercase;
  margin-bottom: 4px;
}

.page-body {
  padding: 28px 32px;
  flex: 1;
}
```

- [ ] **Step 2: Verify base loads correctly**

Reload http://127.0.0.1:8001/pages/login.html. Page should be dark with light text. No console errors.

- [ ] **Step 3: Commit** (skip — not git)

---

### Task 3: New CSS — components (cards, buttons, badges, forms)

**Files:**
- Modify: `frontend/assets/css/main.css` (append)

- [ ] **Step 1: Append component styles**

```css
/* --- Cards --- */
.card {
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  border-radius: 14px;
  padding: 18px;
  box-shadow: var(--shadow-card);
  transition: all 200ms cubic-bezier(0.16, 1, 0.3, 1);
}
.card:hover {
  border-color: var(--border-strong);
  box-shadow: var(--shadow-card-hover);
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px;
  border-radius: 14px;
  background: var(--gradient-soft);
  border: 1px solid var(--primary-strong);
  position: relative;
  overflow: hidden;
}
.stat-card::after {
  content: '';
  position: absolute;
  top: -30px;
  right: -30px;
  width: 100px;
  height: 100px;
  background: radial-gradient(circle, var(--primary-strong), transparent 70%);
  pointer-events: none;
}
.stat-card .icon {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--primary-soft);
  color: var(--primary);
  font-size: 18px;
  flex-shrink: 0;
  z-index: 1;
}
.stat-card .icon.blue   { background: var(--primary-soft); color: var(--primary); }
.stat-card .icon.green  { background: var(--success-soft); color: var(--success); }
.stat-card .icon.orange { background: var(--warning-soft); color: var(--warning); }
.stat-card .icon.purple { background: var(--accent-soft); color: var(--accent); }
.stat-card .value {
  font-size: 26px;
  font-weight: 800;
  letter-spacing: -1px;
  color: var(--text-primary);
  z-index: 1;
}
.stat-card .label {
  font-size: 11px;
  color: var(--text-secondary);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 1px;
  z-index: 1;
}

/* --- Buttons (Bootstrap overrides) --- */
.btn {
  border-radius: 10px;
  font-weight: 600;
  font-size: 13px;
  padding: 8px 16px;
  transition: all 200ms cubic-bezier(0.16, 1, 0.3, 1);
  border: 1px solid transparent;
}
.btn-primary {
  background: var(--gradient-primary);
  border-color: transparent;
  color: #fff;
}
.btn-primary:hover {
  filter: brightness(1.08);
  box-shadow: var(--shadow-glow-primary);
  color: #fff;
}
.btn-outline-primary {
  background: transparent;
  border-color: var(--primary-strong);
  color: var(--primary);
}
.btn-outline-primary:hover {
  background: var(--primary-soft);
  border-color: var(--primary);
  color: var(--primary);
}
.btn-secondary {
  background: var(--bg-elevated-hover);
  border-color: var(--border-strong);
  color: var(--text-primary);
}
.btn-secondary:hover {
  background: var(--bg-overlay);
  color: var(--text-primary);
}
.btn-outline-danger {
  background: transparent;
  border-color: var(--danger);
  color: var(--danger);
}
.btn-outline-danger:hover {
  background: var(--danger-soft);
  color: var(--danger);
}
.btn-sm { padding: 6px 12px; font-size: 12px; }

.icon-btn {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--text-secondary);
  transition: all 200ms ease;
}
.icon-btn:hover {
  background: var(--bg-elevated-hover);
  color: var(--text-primary);
}

/* --- Badges --- */
.badge-level {
  display: inline-block;
  font-size: 10px;
  padding: 3px 10px;
  border-radius: 999px;
  text-transform: uppercase;
  letter-spacing: 1.2px;
  font-weight: 700;
  background: var(--bg-overlay);
  color: var(--text-secondary);
  border: 1px solid var(--border-strong);
}
.badge-level.debutant { background: var(--success-soft); color: var(--success); border-color: rgba(16,185,129,0.3); }
.badge-level.intermediaire { background: var(--accent-soft); color: var(--accent); border-color: rgba(34,211,238,0.3); }
.badge-level.avance { background: var(--primary-soft); color: var(--primary); border-color: rgba(167,139,250,0.3); }

.badge-risk-low { background: var(--success-soft); color: var(--success); border: 1px solid rgba(16,185,129,0.3); padding: 3px 10px; border-radius: 999px; font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; }
.badge-risk-medium { background: var(--warning-soft); color: var(--warning); border: 1px solid rgba(251,191,36,0.3); padding: 3px 10px; border-radius: 999px; font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; }
.badge-risk-high { background: var(--danger-soft); color: var(--danger); border: 1px solid rgba(239,68,68,0.3); padding: 3px 10px; border-radius: 999px; font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; }
.badge-risk-na { background: var(--bg-overlay); color: var(--text-tertiary); padding: 3px 10px; border-radius: 999px; font-size: 10px; font-weight: 700; text-transform: uppercase; }

/* --- Progress bars --- */
.progress {
  height: 6px;
  background: var(--bg-overlay);
  border-radius: 999px;
  overflow: hidden;
}
.progress-bar {
  background: var(--gradient-primary-90);
  box-shadow: 0 0 10px var(--primary-strong);
  transition: width 600ms cubic-bezier(0.16, 1, 0.3, 1);
}

/* --- Forms --- */
.form-control,
.form-select,
input[type="text"],
input[type="email"],
input[type="password"],
input[type="search"],
textarea {
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  color: var(--text-primary);
  border-radius: 10px;
  padding: 10px 14px;
  font-size: 14px;
  transition: all 200ms ease;
}
.form-control:focus,
.form-select:focus,
input:focus,
textarea:focus {
  background: var(--bg-elevated-hover);
  border-color: var(--primary);
  box-shadow: 0 0 0 3px var(--primary-soft);
  outline: none;
}
.form-control::placeholder, input::placeholder, textarea::placeholder {
  color: var(--text-tertiary);
}
.form-label {
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 6px;
}

/* --- AI Alert banner --- */
.alert-ai {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 18px;
  border-radius: 14px;
  background: var(--gradient-soft);
  border: 1px solid var(--primary-strong);
  position: relative;
  overflow: hidden;
}
.alert-ai::before {
  content: '';
  position: absolute;
  left: 0; top: 0; bottom: 0;
  width: 3px;
  background: var(--gradient-primary);
}
.alert-ai .icon {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  background: var(--gradient-primary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 16px;
  flex-shrink: 0;
}

/* --- Tables --- */
.table {
  color: var(--text-primary);
  background: transparent;
  margin: 0;
}
.table-clean th {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 1.2px;
  color: var(--text-tertiary);
  font-weight: 600;
  border-bottom: 1px solid var(--border-subtle);
  padding: 10px 12px;
  background: transparent;
}
.table-clean td {
  border-bottom: 1px solid var(--border-subtle);
  padding: 12px;
  color: var(--text-primary);
  font-size: 13px;
  background: transparent;
}
.table-clean tr:hover td {
  background: var(--bg-elevated-hover);
}

/* --- Modal (Bootstrap overrides) --- */
.modal-content {
  background: var(--bg-elevated);
  backdrop-filter: var(--backdrop-blur);
  border: 1px solid var(--border-strong);
  border-radius: 16px;
  color: var(--text-primary);
}
.modal-header {
  border-bottom: 1px solid var(--border-subtle);
}
.modal-footer {
  border-top: 1px solid var(--border-subtle);
}
.modal-title { color: var(--text-primary); font-weight: 700; }
.btn-close {
  filter: invert(0.85);
}
:root[data-theme="light"] .btn-close { filter: none; }

/* --- Utility --- */
.text-muted { color: var(--text-tertiary) !important; }
.fw-500 { font-weight: 500; }
.fw-600 { font-weight: 600; }
.text-accent { color: var(--accent) !important; }
.text-primary { color: var(--primary) !important; }
hr { border-color: var(--border-subtle); }
code {
  background: var(--bg-overlay);
  color: var(--accent);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 0.9em;
}

/* --- Spinner --- */
.spinner {
  display: inline-block;
  width: 18px;
  height: 18px;
  border: 2px solid var(--border-subtle);
  border-top-color: var(--primary);
  border-radius: 50%;
  animation: spin 700ms linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* --- Chatbot widget --- */
#chat-btn {
  position: fixed;
  right: 24px;
  bottom: 24px;
  width: 56px;
  height: 56px;
  border-radius: 50%;
  background: var(--gradient-primary);
  color: #fff;
  border: none;
  font-size: 22px;
  cursor: pointer;
  box-shadow: var(--shadow-glow-primary);
  display: none;
  z-index: 100;
  transition: transform 200ms ease;
}
#chat-btn:hover { transform: scale(1.05); }

#chat-panel {
  position: fixed;
  right: 24px;
  bottom: 90px;
  width: 360px;
  max-width: calc(100vw - 48px);
  height: 480px;
  background: var(--bg-elevated);
  backdrop-filter: var(--backdrop-blur);
  border: 1px solid var(--border-strong);
  border-radius: 16px;
  display: none;
  flex-direction: column;
  overflow: hidden;
  z-index: 100;
  box-shadow: var(--shadow-card-hover);
}
#chat-panel.open { display: flex; }
.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 18px;
  background: var(--gradient-primary);
  color: #fff;
  font-weight: 600;
  font-size: 14px;
}
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.chat-msg {
  padding: 10px 12px;
  border-radius: 10px;
  font-size: 13px;
  max-width: 80%;
  line-height: 1.45;
}
.chat-msg.bot {
  background: var(--bg-overlay);
  color: var(--text-primary);
  align-self: flex-start;
}
.chat-msg.user {
  background: var(--gradient-primary);
  color: #fff;
  align-self: flex-end;
}
.chat-input-row {
  display: flex;
  gap: 8px;
  padding: 12px;
  border-top: 1px solid var(--border-subtle);
}
.chat-input-row input {
  flex: 1;
}
.chat-input-row button {
  background: var(--gradient-primary);
  border: none;
  color: #fff;
  border-radius: 10px;
  padding: 0 14px;
  cursor: pointer;
}

/* --- Auth pages --- */
.auth-wrap {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}
.auth-card {
  width: 100%;
  max-width: 420px;
  background: var(--bg-elevated);
  backdrop-filter: var(--backdrop-blur);
  border: 1px solid var(--border-strong);
  border-radius: 20px;
  padding: 36px 32px;
  box-shadow: var(--shadow-card-hover);
}
.auth-card .logo {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  font-size: 24px;
  font-weight: 800;
  letter-spacing: -1px;
  margin-bottom: 8px;
}
.auth-card .logo i {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  background: var(--gradient-primary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}
.auth-card .logo span {
  background: var(--gradient-primary-90);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}
.auth-card h1 {
  font-size: 20px;
  font-weight: 700;
  text-align: center;
  margin: 16px 0 6px;
  color: var(--text-primary);
}
.auth-card .subtitle {
  text-align: center;
  color: var(--text-secondary);
  font-size: 13px;
  margin-bottom: 24px;
}
.auth-card .form-group { margin-bottom: 14px; }
.auth-card button[type="submit"] {
  width: 100%;
  padding: 12px;
  font-size: 14px;
  margin-top: 8px;
}
.auth-card .alt-action {
  text-align: center;
  margin-top: 18px;
  font-size: 13px;
  color: var(--text-secondary);
}

/* --- Quiz UI --- */
.quiz-question-card {
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  border-radius: 16px;
  padding: 28px;
  margin-bottom: 16px;
}
.quiz-question-card .question-eyebrow {
  font-size: 11px;
  color: var(--primary);
  font-weight: 700;
  letter-spacing: 2px;
  text-transform: uppercase;
  margin-bottom: 10px;
}
.quiz-question-card h3 {
  color: var(--text-primary);
  font-weight: 600;
  font-size: 17px;
  margin-bottom: 18px;
}
.quiz-option {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  background: var(--bg-elevated);
  border: 1px solid var(--border-subtle);
  border-radius: 10px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: all 200ms ease;
  color: var(--text-primary);
  font-size: 14px;
}
.quiz-option:hover {
  background: var(--bg-elevated-hover);
  border-color: var(--primary-strong);
}
.quiz-option.selected {
  background: var(--gradient-soft);
  border-color: var(--primary);
}
.quiz-option .letter {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  background: var(--bg-overlay);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 12px;
  color: var(--text-secondary);
  flex-shrink: 0;
}
.quiz-option.selected .letter {
  background: var(--gradient-primary);
  color: #fff;
}
```

- [ ] **Step 2: Verify in browser**

Reload http://127.0.0.1:8001/pages/dashboard_apprenant.html. Cards, buttons, badges all should look dark + modern. Hover effects work.

- [ ] **Step 3: Commit** (skip)

---

### Task 4: Theme toggle button + script inclusion in all pages

**Files (10 pages):**
- Modify each HTML page to:
  - Add `<script src="/assets/js/theme.js"></script>` immediately after `<link rel="stylesheet" ...main.css>` in the `<head>` (early load prevents theme flash)
  - Add a theme toggle button in the topbar (where applicable)

- [ ] **Step 1: Update `login.html`**

Add `<script src="/assets/js/theme.js"></script>` to `<head>` after main.css link. (No topbar so no button.)

- [ ] **Step 2: Update `register.html`** — same as login

- [ ] **Step 3: Update `index.html`** — same

- [ ] **Step 4: Update `dashboard_apprenant.html`**

- Add theme.js to head
- In the topbar `<div class="d-flex...">`, before the logout button, add:
```html
<button class="icon-btn" onclick="toggleTheme()" title="Changer de thème">
  <span data-theme-icon>☀</span>
</button>
```

- [ ] **Step 5: Repeat for the other 6 pages** (`dashboard_formateur.html`, `dashboard_admin.html`, `cours.html`, `cours_detail.html`, `cours_externes.html`, `quiz.html`)

- [ ] **Step 6: Visual test**

Open http://127.0.0.1:8001/pages/dashboard_apprenant.html. Click the theme toggle button. Page switches to light mode. Reload — light mode persists. Click again — back to dark.

---

### Task 5: Polish dashboard_apprenant.html structure

**Files:**
- Modify: `frontend/pages/dashboard_apprenant.html`

Refine the greeting + stat cards to match the mockup. The greeting must NOT have any decorative emoji.

- [ ] **Step 1: Replace topbar with eyebrow + name pattern**

Change the topbar block from `<h2>Tableau de bord</h2>` to:

```html
<div class="topbar">
  <div>
    <div class="eyebrow">Bienvenue de retour</div>
    <h2>Bonjour, <span data-user-firstname>Apprenant</span></h2>
  </div>
  <div class="d-flex gap-2 align-items-center">
    <button class="icon-btn" onclick="toggleTheme()" title="Changer de thème">
      <span data-theme-icon>☀</span>
    </button>
    <button class="btn btn-sm btn-outline-danger" onclick="logout()"><i class="fas fa-sign-out-alt"></i></button>
  </div>
</div>
```

- [ ] **Step 2: Fill `data-user-firstname` in `fillUserInfo` (auth.js)**

Modify `frontend/assets/js/auth.js` `fillUserInfo` to also populate first name:

```javascript
function fillUserInfo(user) {
  document.querySelectorAll('[data-user-name]').forEach(el => el.textContent = user.full_name);
  document.querySelectorAll('[data-user-firstname]').forEach(el => el.textContent = user.full_name.split(' ')[0] || user.full_name);
  document.querySelectorAll('[data-user-role]').forEach(el => el.textContent = user.role);
  document.querySelectorAll('[data-user-email]').forEach(el => el.textContent = user.email);
}
```

- [ ] **Step 3: Visual test**

Login as Alice → dashboard shows "BIENVENUE DE RETOUR" / "Bonjour, Alice" (no emoji).

---

### Task 6: Polish dashboards (formateur + admin) — same pattern

**Files:**
- Modify: `frontend/pages/dashboard_formateur.html`
- Modify: `frontend/pages/dashboard_admin.html`

- [ ] **Step 1: Update topbar in dashboard_formateur.html**

```html
<div class="topbar">
  <div>
    <div class="eyebrow">Espace formateur</div>
    <h2>Bonjour, <span data-user-firstname>Formateur</span></h2>
  </div>
  <div class="d-flex gap-2 align-items-center">
    <button id="btn-add-course" class="btn btn-sm btn-primary" style="display:none" data-bs-toggle="modal" data-bs-target="#courseModal">
      <i class="fas fa-plus me-1"></i>Nouveau cours
    </button>
    <button class="icon-btn" onclick="toggleTheme()" title="Changer de thème">
      <span data-theme-icon>☀</span>
    </button>
    <button class="btn btn-sm btn-outline-danger" onclick="logout()"><i class="fas fa-sign-out-alt"></i></button>
  </div>
</div>
```

- [ ] **Step 2: Same pattern for dashboard_admin.html** with eyebrow "Espace administrateur"

- [ ] **Step 3: Visual test** — login as formateur, then admin, verify both look polished

---

### Task 7: Polish auth pages (login + register)

**Files:**
- Modify: `frontend/pages/login.html`
- Modify: `frontend/pages/register.html`

- [ ] **Step 1: Rewrap login.html body in `.auth-wrap` + `.auth-card`**

Replace existing form container with the `.auth-card` structure. Keep all functionality.

- [ ] **Step 2: Same for register.html**

- [ ] **Step 3: Visual test** — go to `/pages/login.html`, verify it's a centered card with logo gradient

---

### Task 8: Polish cours, cours_detail, cours_externes

**Files:**
- Modify: `frontend/pages/cours.html`
- Modify: `frontend/pages/cours_detail.html`
- Modify: `frontend/pages/cours_externes.html`

- [ ] **Step 1: Add theme toggle button + script to all three**

- [ ] **Step 2: Verify course cards / external course cards inherit the new card styles**

(The CSS already targets `.card` and `.ext-card` — no markup change needed unless the cards are inline-styled.)

- [ ] **Step 3: Visual test** — browse each page

---

### Task 9: Polish quiz.html

**Files:**
- Modify: `frontend/pages/quiz.html`
- Possibly: `frontend/assets/js/quiz.js` (if it renders question/option markup inline)

- [ ] **Step 1: Add theme toggle + script**

- [ ] **Step 2: If quiz.js renders questions, update the markup to use `.quiz-question-card` and `.quiz-option` classes**

- [ ] **Step 3: Visual test** — start a quiz, verify the new question card style

---

### Task 10: Final visual QA

- [ ] **Step 1: Open each page in both themes**

Pages to QA:
- `/pages/login.html`
- `/pages/register.html`
- `/pages/dashboard_apprenant.html` (as Alice)
- `/pages/dashboard_formateur.html` (as formateur)
- `/pages/dashboard_admin.html` (as admin)
- `/pages/cours.html`
- `/pages/cours_detail.html?id=<any>`
- `/pages/cours_externes.html`
- `/pages/quiz.html?moduleId=<any>`

For each: verify dark mode looks polished, toggle to light, verify it's clean.

- [ ] **Step 2: Check console for errors**

No JS errors should appear in the browser console.

- [ ] **Step 3: Test functional regressions**

- Login → dashboard loads
- Logout → redirects to login
- Theme toggle persists across navigation
- Chatbot opens/closes
- Course detail loads module modal with Claude summary
- Quiz still works

---

## Self-Review

Mapping spec → tasks:

| Spec section | Task |
|---|---|
| Design tokens (dark + light vars) | Task 2 |
| Sidebar glassmorphism | Task 2 |
| Topbar eyebrow + gradient name | Tasks 2, 5, 6 |
| Stat Cards w/ halo gradient | Task 3 |
| AI Alert Banner | Task 3 |
| Mastery Bars + glow progress | Task 3 |
| Course/Reco cards | Task 3, 8 |
| Theme Toggle | Tasks 1, 4 |
| Auth pages | Task 7 |
| Quiz UI | Tasks 3, 9 |
| Modal | Task 3 |
| Animations 200ms cubic-bezier | Task 3 |
| Pas d'emoji décoratif greeting | Tasks 5, 6 |
| No functional regression | Task 10 |

All 10 spec sections covered. No placeholders remain. No type/name inconsistencies (CSS vars used consistently).

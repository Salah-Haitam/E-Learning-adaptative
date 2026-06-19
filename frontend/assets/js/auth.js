function saveSession(data) {
  localStorage.setItem('access_token', data.access_token);
  localStorage.setItem('refresh_token', data.refresh_token);
  localStorage.setItem('user', JSON.stringify(data.user));
}

function getUser() {
  try { return JSON.parse(localStorage.getItem('user')); } catch { return null; }
}

function isLoggedIn() {
  return !!localStorage.getItem('access_token');
}

function requireAuth() {
  if (!isLoggedIn()) {
    window.location.href = '/pages/login.html';
    return null;
  }
  return getUser();
}

function requireRole(role) {
  const user = requireAuth();
  if (!user) return null;
  if (user.role !== role) {
    redirectByRole(user.role);
    return null;
  }
  return user;
}

function redirectByRole(role) {
  const map = {
    apprenant: '/pages/dashboard_apprenant.html',
    formateur: '/pages/dashboard_formateur.html',
    admin: '/pages/dashboard_admin.html',
  };
  window.location.href = map[role] || '/pages/login.html';
}

function fillUserInfo(user) {
  document.querySelectorAll('[data-user-name]').forEach(el => el.textContent = user.full_name);
  document.querySelectorAll('[data-user-firstname]').forEach(el => el.textContent = (user.full_name || '').split(' ')[0] || user.full_name);
  document.querySelectorAll('[data-user-role]').forEach(el => el.textContent = user.role);
  document.querySelectorAll('[data-user-email]').forEach(el => el.textContent = user.email);
}

// ── Login form ────────────────────────────────────────
function initLoginForm() {
  const form = document.getElementById('login-form');
  if (!form) return;

  if (isLoggedIn()) { redirectByRole(getUser()?.role); return; }

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = form.querySelector('[type=submit]');
    const errEl = document.getElementById('login-error');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span>';
    errEl.textContent = '';

    try {
      const data = await authAPI.login({
        email: form.email.value.trim(),
        password: form.password.value,
      });
      saveSession(data);
      redirectByRole(data.user.role);
    } catch (err) {
      errEl.textContent = err.detail || 'Identifiants incorrects';
      btn.disabled = false;
      btn.textContent = 'Se connecter';
    }
  });
}

// ── Register form ─────────────────────────────────────
function initRegisterForm() {
  const form = document.getElementById('register-form');
  if (!form) return;

  if (isLoggedIn()) { redirectByRole(getUser()?.role); return; }

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = form.querySelector('[type=submit]');
    const errEl = document.getElementById('register-error');
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner"></span>';
    errEl.textContent = '';

    if (form.password.value !== form.password2.value) {
      errEl.textContent = 'Les mots de passe ne correspondent pas';
      btn.disabled = false;
      btn.textContent = "S'inscrire";
      return;
    }

    try {
      const data = await authAPI.register({
        email: form.email.value.trim(),
        password: form.password.value,
        full_name: form.full_name.value.trim(),
        role: form.role.value,
        initial_level: form.initial_level?.value || 'debutant',
      });
      saveSession(data);
      redirectByRole(data.user.role);
    } catch (err) {
      errEl.textContent = err.detail || "Erreur lors de l'inscription";
      btn.disabled = false;
      btn.textContent = "S'inscrire";
    }
  });
}

// ── Chatbot widget ────────────────────────────────────
function initChatbot() {
  const btn = document.getElementById('chat-btn');
  const panel = document.getElementById('chat-panel');
  const closeBtn = document.getElementById('chat-close');
  const sendBtn = document.getElementById('chat-send');
  const input = document.getElementById('chat-input');
  const messages = document.getElementById('chat-messages');

  if (!btn) return;

  btn.addEventListener('click', () => panel.classList.toggle('open'));
  closeBtn?.addEventListener('click', () => panel.classList.remove('open'));

  function appendMsg(text, role) {
    const div = document.createElement('div');
    div.className = `chat-msg ${role}`;
    div.textContent = text;
    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
  }

  async function sendMessage() {
    const text = input.value.trim();
    if (!text) return;
    input.value = '';
    appendMsg(text, 'user');

    const typing = document.createElement('div');
    typing.className = 'chat-msg bot';
    typing.textContent = '...';
    messages.appendChild(typing);
    messages.scrollTop = messages.scrollHeight;

    try {
      const res = await chatAPI.send(text);
      typing.textContent = res.response;
    } catch {
      typing.textContent = "Erreur de connexion. Réessayez.";
    }
  }

  sendBtn?.addEventListener('click', sendMessage);
  input?.addEventListener('keydown', (e) => { if (e.key === 'Enter') sendMessage(); });

  // Load recent history
  chatAPI.history().then(history => {
    history.forEach(m => appendMsg(m.content, m.role === 'assistant' ? 'bot' : 'user'));
  }).catch(() => {});
}

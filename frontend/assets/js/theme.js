(function () {
  const STORAGE_KEY = 'eduai-theme';
  const html = document.documentElement;

  function getStoredTheme() {
    return localStorage.getItem(STORAGE_KEY) || 'dark';
  }

  function applyTheme(theme) {
    html.setAttribute('data-theme', theme);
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

  applyTheme(getStoredTheme());
  window.toggleTheme = toggleTheme;
})();

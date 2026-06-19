const API_BASE = '';

async function api(endpoint, method = 'GET', body = null, auth = true) {
  const headers = { 'Content-Type': 'application/json' };
  if (auth) {
    const token = localStorage.getItem('access_token');
    if (token) headers['Authorization'] = `Bearer ${token}`;
  }

  const opts = { method, headers };
  if (body) opts.body = JSON.stringify(body);

  const res = await fetch(API_BASE + endpoint, opts);

  if (res.status === 401) {
    const refreshed = await tryRefresh();
    if (refreshed) {
      headers['Authorization'] = `Bearer ${localStorage.getItem('access_token')}`;
      const retry = await fetch(API_BASE + endpoint, { ...opts, headers });
      if (!retry.ok) throw await retry.json();
      return retry.json();
    } else {
      logout();
      return;
    }
  }

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Unknown error' }));
    throw err;
  }

  return res.status === 204 ? null : res.json();
}

async function tryRefresh() {
  const refresh = localStorage.getItem('refresh_token');
  if (!refresh) return false;
  try {
    const res = await fetch(API_BASE + '/auth/refresh', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: refresh }),
    });
    if (!res.ok) return false;
    const data = await res.json();
    localStorage.setItem('access_token', data.access_token);
    return true;
  } catch {
    return false;
  }
}

function logout() {
  localStorage.clear();
  window.location.href = '/pages/login.html';
}

// Auth
const authAPI = {
  register: (d) => api('/auth/register', 'POST', d, false),
  login: (d) => api('/auth/login', 'POST', d, false),
  me: () => api('/auth/me'),
};

// Users
const usersAPI = {
  me: () => api('/users/me'),
  updateMe: (d) => api('/users/me', 'PUT', d),
  list: () => api('/users/'),
  listApprenants: () => api('/users/apprenants'),
  delete: (id) => api(`/users/${id}`, 'DELETE'),
};

// Courses
const coursesAPI = {
  list: () => api('/courses/'),
  get: (id) => api(`/courses/${id}`),
  create: (d) => api('/courses/', 'POST', d),
  update: (id, d) => api(`/courses/${id}`, 'PUT', d),
  delete: (id) => api(`/courses/${id}`, 'DELETE'),
  modules: (id) => api(`/courses/${id}/modules`),
  createModule: (courseId, d) => api(`/courses/${courseId}/modules`, 'POST', d),
  createModuleFromPdf: async (courseId, formData) => {
    const token = localStorage.getItem('access_token');
    const res = await fetch(`/courses/${courseId}/modules/from-pdf`, {
      method: 'POST',
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      body: formData,
    });
    if (!res.ok) throw await res.json().catch(() => ({ detail: 'Module creation failed' }));
    return res.json();
  },
  deleteModule: (courseId, moduleId) => api(`/courses/${courseId}/modules/${moduleId}`, 'DELETE'),
  uploadPdf: async (courseId, moduleId, file) => {
    const fd = new FormData();
    fd.append('file', file);
    const token = localStorage.getItem('access_token');
    const res = await fetch(`/courses/${courseId}/modules/${moduleId}/pdf`, {
      method: 'POST',
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      body: fd,
    });
    if (!res.ok) throw await res.json().catch(() => ({ detail: 'Upload failed' }));
    return res.json();
  },
  deletePdf: (courseId, moduleId) => api(`/courses/${courseId}/modules/${moduleId}/pdf`, 'DELETE'),
  pdfUrl: (courseId, moduleId) => `/courses/${courseId}/modules/${moduleId}/pdf`,
  adaptive: (courseId) => api(`/courses/${courseId}/adaptive`),
  certificate: (courseId) => api(`/courses/${courseId}/certificate`),
  certificatePdfUrl: (courseId) => `/courses/${courseId}/certificate.pdf`,
};

// Progress
const progressAPI = {
  all: () => api('/progress/'),
  course: (id) => api(`/progress/${id}`),
  quizScores: (id) => api(`/progress/${id}/quiz-scores`),
  update: (d) => api('/progress/', 'POST', d),
};

// Quiz
const quizAPI = {
  get: (moduleId) => api(`/quiz/${moduleId}`),
  summary: (moduleId) => api(`/quiz/summary/${moduleId}`),
  submit: (d) => api('/quiz/submit', 'POST', d),
};

// Agent
const agentAPI = {
  run: () => api('/agent/run', 'POST'),
  diagnostic: () => api('/agent/diagnostic'),
  diagnosticFor: (userId) => api(`/agent/diagnostic/${userId}`),
  recommendations: () => api('/agent/recommendations'),
  runClusters: () => api('/agent/clusters', 'POST'),
  getClusters: () => api('/agent/clusters'),
  externalRecommendations: (topK = 6) => api(`/agent/external-recommendations?top_k=${topK}`),
  externalCourseContent: (courseId) => api(`/agent/external-recommendations/${courseId}/content`),
};

// Chat
const chatAPI = {
  send: (message) => api('/chat/message', 'POST', { message }),
  history: () => api('/chat/history'),
};

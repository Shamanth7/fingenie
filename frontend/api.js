const API_BASE = 'http://localhost:8000';

function getToken() {
  return localStorage.getItem('fg_token');
}

function requireAuth() {
  if (!getToken()) window.location.href = 'index.html';
}

function logout() {
  localStorage.removeItem('fg_token');
  localStorage.removeItem('fg_user');
  window.location.href = 'index.html';
}

async function apiFetch(path, options = {}) {
  const token = getToken();
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (res.status === 401) {
    logout();
    return;
  }

  const data = res.headers.get('content-type')?.includes('application/json')
    ? await res.json()
    : await res.text();

  if (!res.ok) throw new Error(data?.detail || `Error ${res.status}`);
  return data;
}

// ── Toast notification ──────────────────────────────────────────────────────
function showToast(msg, type = 'success') {
  let t = document.getElementById('toast');
  if (!t) {
    t = document.createElement('div');
    t.id = 'toast';
    document.body.appendChild(t);
  }
  t.textContent = msg;
  t.className = `show ${type}`;
  clearTimeout(t._timer);
  t._timer = setTimeout(() => t.classList.remove('show'), 3000);
}

// ── Sidebar hydration ───────────────────────────────────────────────────────
async function hydrateSidebar() {
  try {
    const user = await apiFetch('/auth/me');
    localStorage.setItem('fg_user', JSON.stringify(user));

    const initial = (user.username || '?')[0].toUpperCase();
    document.querySelectorAll('.avatar').forEach(el => el.textContent = initial);
    document.querySelectorAll('.sidebar-username').forEach(el => el.textContent = user.username);
    document.querySelectorAll('.sidebar-band').forEach(el => el.textContent = `Age ${user.age} · ${user.age_band}`);
  } catch (e) {
    console.error('Sidebar hydration failed', e);
  }
}

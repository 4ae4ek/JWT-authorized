function setTokens(access, refresh) {
  if (access) localStorage.setItem('access', access);
  if (refresh) localStorage.setItem('refresh', refresh);
}

function getAccess() {
  return localStorage.getItem('access') || '';
}

function getRefresh() {
  return localStorage.getItem('refresh') || '';
}

function clearTokens() {
  localStorage.removeItem('access');
  localStorage.removeItem('refresh');
}

function base64UrlDecode(str) {
  try {
    const pad = (s) => s + '='.repeat((4 - (s.length % 4)) % 4);
    const b64 = pad(str.replace(/-/g, '+').replace(/_/g, '/'));
    const decoded = atob(b64);
    const bytes = new Uint8Array(decoded.length);
    for (let i = 0; i < decoded.length; i++) bytes[i] = decoded.charCodeAt(i);
    const decoder = new TextDecoder();
    return decoder.decode(bytes);
  } catch (_) {
    return '';
  }
}

function decodeJwt(token) {
  try {
    const parts = token.split('.');
    if (parts.length !== 3) return null;
    const json = base64UrlDecode(parts[1]);
    return JSON.parse(json);
  } catch (_) {
    return null;
  }
}

function currentUserEmail() {
  const token = getAccess();
  if (!token) return null;
  const payload = decodeJwt(token);
  return payload && payload.sub ? payload.sub : null;
}

async function tryRefresh() {
  const refresh = getRefresh();
  if (!refresh) return false;
  const res = await fetch('/api/auth/refresh', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refresh })
  });
  if (!res.ok) return false;
  const data = await res.json();
  setTokens(data.access_token, data.refresh_token);
  return true;
}

async function authFetch(url, options = {}) {
  const headers = Object.assign({}, options.headers || {}, {
    'Authorization': `Bearer ${getAccess()}`
  });
  let res = await fetch(url, Object.assign({}, options, { headers }));
  if (res.status === 401) {
    const refreshed = await tryRefresh();
    if (!refreshed) return res;
    const headers2 = Object.assign({}, options.headers || {}, {
      'Authorization': `Bearer ${getAccess()}`
    });
    res = await fetch(url, Object.assign({}, options, { headers: headers2 }));
  }
  return res;
}

function requireAuth() {
  if (!getAccess()) {
    window.location.href = '/web/index.html';
  }
}

function logout() {
  clearTokens();
  window.location.href = '/web/index.html';
}



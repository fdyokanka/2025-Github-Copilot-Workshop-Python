async function api(path, options = {}) {
  const res = await fetch(`/api${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.message || `API error: ${res.status}`);
  }
  return data;
}

export async function startFocus(durationMinutes) {
  return api('/session/focus', {
    method: 'POST',
    body: JSON.stringify(durationMinutes ? { duration_minutes: durationMinutes } : {}),
  });
}

export async function startBreak(short = true) {
  return api('/session/break', {
    method: 'POST',
    body: JSON.stringify({ short }),
  });
}

export async function completeSession(id) {
  return api(`/session/${id}/complete`, { method: 'POST' });
}

export async function cancelSession(id) {
  return api(`/session/${id}/cancel`, { method: 'POST' });
}

export async function getActive() {
  return api('/session/active', { method: 'GET' });
}

export async function getNextPhase() {
  return api('/plan/next', { method: 'GET' });
}

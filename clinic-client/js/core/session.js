const KEYS = { access: 'clinic_access', refresh: 'clinic_refresh', user: 'clinic_user' };

export function getTokens() {
  return {
    access: localStorage.getItem(KEYS.access),
    refresh: localStorage.getItem(KEYS.refresh),
  };
}

export function saveTokens({ access, refresh }) {
  if (access) localStorage.setItem(KEYS.access, access);
  if (refresh) localStorage.setItem(KEYS.refresh, refresh);
}

export function getUser() {
  try {
    return JSON.parse(localStorage.getItem(KEYS.user));
  } catch {
    return null;
  }
}

export function saveUser(user) {
  localStorage.setItem(KEYS.user, JSON.stringify(user));
}

export function clearSession() {
  Object.values(KEYS).forEach((key) => localStorage.removeItem(key));
}

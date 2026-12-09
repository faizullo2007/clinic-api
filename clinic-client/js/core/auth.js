import { api } from './api.js';
import { clearSession, getTokens, getUser, saveTokens, saveUser } from './session.js';

export { getUser };

export const ROLE_NAMES = {
  superadmin: 'Главный администратор',
  reception: 'Регистратура',
  content: 'Контент-менеджер',
  patient: 'Пациент',
};

export function isLoggedIn() {
  return Boolean(getTokens().access && getUser());
}

export function isStaff() {
  const user = getUser();
  return Boolean(user && user.role !== 'patient');
}

export async function login(username, password) {
  const data = await api.post('/auth/login/', { username, password }, { auth: false });
  saveTokens(data);
  saveUser(data.user);
  return data.user;
}

export async function register(form) {
  await api.post('/auth/register/', form, { auth: false });
  return login(form.username, form.password);
}

export async function refreshProfile() {
  const user = await api.get('/auth/me/');
  saveUser(user);
  return user;
}

export function logout() {
  clearSession();
  window.location.href = 'index.html';
}

export function requireAuth() {
  if (!isLoggedIn()) {
    const next = encodeURIComponent(location.pathname.split('/').pop() + location.search + location.hash);
    window.location.href = `login.html?next=${next}`;
    return false;
  }
  return true;
}

export function requireRole(roles) {
  if (!requireAuth()) return false;
  if (!roles.includes(getUser().role)) {
    window.location.href = 'cabinet.html';
    return false;
  }
  return true;
}

import { API_URL } from '../config.js';
import { clearSession, getTokens, saveTokens } from './session.js';

export class ApiError extends Error {
  constructor(status, data) {
    super(formatError(data));
    this.status = status;
    this.data = data || {};
  }
}

function formatError(data) {
  if (!data) return 'Неизвестная ошибка';
  if (typeof data === 'string') return data;
  if (data.detail) return data.detail;
  return Object.entries(data)
    .map(([field, errors]) => {
      const text = Array.isArray(errors) ? errors.join(' ') : String(errors);
      return field === 'non_field_errors' ? text : `${field}: ${text}`;
    })
    .join('\n');
}

async function refreshAccess() {
  const { refresh } = getTokens();
  if (!refresh) return false;
  const res = await fetch(`${API_URL}/auth/refresh/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh }),
  });
  if (!res.ok) {
    clearSession();
    return false;
  }
  saveTokens(await res.json());
  return true;
}

export async function request(path, { method = 'GET', body, auth = true, retry = true } = {}) {
  const url = path.startsWith('http') ? path : API_URL + path;
  const isForm = body instanceof FormData;
  const headers = {};
  if (body && !isForm) headers['Content-Type'] = 'application/json';

  const { access } = getTokens();
  if (auth && access) headers.Authorization = `Bearer ${access}`;

  let res;
  try {
    res = await fetch(url, { method, headers, body: body && !isForm ? JSON.stringify(body) : body });
  } catch {
    throw new ApiError(0, { detail: 'Сервер недоступен. Проверьте, что backend запущен.' });
  }

  if (res.status === 401 && auth && retry && access) {
    const refreshed = await refreshAccess();
    return request(path, { method, body, auth: refreshed, retry: false });
  }

  if (res.status === 204) return null;
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(res.status, data);
  return data;
}

export const api = {
  get: (path, opts) => request(path, opts),
  post: (path, body, opts) => request(path, { ...opts, method: 'POST', body }),
  put: (path, body) => request(path, { method: 'PUT', body }),
  patch: (path, body) => request(path, { method: 'PATCH', body }),
  delete: (path) => request(path, { method: 'DELETE' }),
};

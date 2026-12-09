export function esc(value) {
  return String(value ?? '').replace(/[&<>"']/g, (ch) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[ch]));
}

export const $ = (selector, root = document) => root.querySelector(selector);

const MONTHS = ['янв', 'фев', 'мар', 'апр', 'мая', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек'];
const WEEKDAYS = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'];

export function formatDate(iso) {
  const d = new Date(iso.length === 10 ? `${iso}T00:00:00` : iso);
  return `${d.getDate()} ${MONTHS[d.getMonth()]} ${d.getFullYear()}`;
}

export function formatDateTime(iso) {
  const d = new Date(iso);
  return `${formatDate(iso)}, ${d.toTimeString().slice(0, 5)}`;
}

export function dayMonth(iso) {
  const d = new Date(`${iso}T00:00:00`);
  return { day: d.getDate(), month: MONTHS[d.getMonth()], weekday: WEEKDAYS[(d.getDay() + 6) % 7] };
}

export function workDays(str) {
  return str.split(',').map((n) => WEEKDAYS[Number(n)]).join(', ');
}

export function today() {
  return new Date().toLocaleDateString('sv-SE');
}

export function stars(rating) {
  if (rating == null) return '<span class="muted small">нет оценок</span>';
  const full = Math.round(rating);
  return `<span class="stars" title="${Number(rating).toFixed(1)}">${'★'.repeat(full)}<span class="off">${'★'.repeat(5 - full)}</span></span>`;
}

export const STATUS_BADGE = {
  scheduled: 'badge',
  completed: 'badge badge-success',
  no_show: 'badge badge-danger',
};

export const loading = (text = 'Загрузка…') => `<div class="loading">${text}</div>`;
export const empty = (text = 'Пока ничего нет') => `<div class="empty">${esc(text)}</div>`;
export const errorBox = (err) => `<div class="error-box">${esc(err.message || err)}</div>`;

export function renderPagination(container, data, onPage) {
  container.innerHTML = '';
  if (!data || data.total_pages <= 1) return;
  const add = (label, page, { active = false, disabled = false } = {}) => {
    const btn = document.createElement('button');
    btn.className = `btn btn-sm ${active ? '' : 'btn-outline'}`;
    btn.textContent = label;
    btn.disabled = disabled;
    btn.addEventListener('click', () => onPage(page));
    container.append(btn);
  };
  add('←', data.current_page - 1, { disabled: !data.previous });
  for (let p = 1; p <= data.total_pages; p += 1) add(p, p, { active: p === data.current_page });
  add('→', data.current_page + 1, { disabled: !data.next });
}

export function toast(message, type = '') {
  let wrap = $('.toast-wrap');
  if (!wrap) {
    wrap = document.createElement('div');
    wrap.className = 'toast-wrap';
    document.body.append(wrap);
  }
  const el = document.createElement('div');
  el.className = `toast ${type}`;
  el.textContent = message;
  wrap.append(el);
  setTimeout(() => el.remove(), 3500);
}

export function openModal(html, { wide = false } = {}) {
  closeModal();
  const backdrop = document.createElement('div');
  backdrop.className = 'modal-backdrop';
  backdrop.innerHTML = `<div class="modal ${wide ? 'wide' : ''}" role="dialog">
      <button class="modal-close" aria-label="Закрыть">&times;</button>${html}</div>`;
  backdrop.addEventListener('click', (e) => {
    if (e.target === backdrop || e.target.classList.contains('modal-close')) closeModal();
  });
  document.body.append(backdrop);
  return backdrop.querySelector('.modal');
}

export function closeModal() {
  $('.modal-backdrop')?.remove();
}

document.addEventListener('keydown', (e) => e.key === 'Escape' && closeModal());

export function formData(form) {
  const data = Object.fromEntries(new FormData(form).entries());
  Object.keys(data).forEach((key) => { if (data[key] === '') delete data[key]; });
  return data;
}

export function showFormErrors(form, err) {
  form.querySelectorAll('.field-error').forEach((el) => el.remove());
  let shown = false;
  Object.entries(err.data || {}).forEach(([field, messages]) => {
    const input = form.elements[field];
    if (!input || !input.closest) return;
    const p = document.createElement('div');
    p.className = 'field-error';
    p.textContent = [].concat(messages).join(' ');
    input.closest('label')?.append(p);
    shown = true;
  });
  if (!shown) toast(err.message, 'error');
}

export function debounce(fn, ms = 350) {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), ms);
  };
}

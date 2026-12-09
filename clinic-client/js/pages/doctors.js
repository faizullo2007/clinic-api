import { api } from '../core/api.js';
import { doctorCard } from '../ui/cards.js';
import { $, debounce, errorBox, esc, formatDate, loading, openModal, stars, workDays } from '../ui/components.js';
import { createList } from '../ui/list.js';
import { renderLayout } from '../ui/layout.js';

renderLayout();

const search = $('#search');
const specialty = $('#specialty');
const ordering = $('#ordering');

const initialSpecialty = new URLSearchParams(location.search).get('specialty') || '';

const load = createList({
  endpoint: '/doctors/',
  render: doctorCard,
  emptyText: 'Врачи не найдены',
  getParams: () => ({ search: search.value, specialty: specialty.value, ordering: ordering.value }),
});

async function loadSpecialties() {
  const specs = await api.get('/specialties/');
  specialty.innerHTML += specs.map((s) => `<option value="${s.id}">${esc(s.name)}</option>`).join('');
  specialty.value = initialSpecialty;
}

async function showDoctor(id) {
  const modal = openModal(loading(), { wide: true });
  try {
    const [doctor, reviews] = await Promise.all([
      api.get(`/doctors/${id}/`),
      api.get(`/doctors/${id}/reviews/?page_size=20`),
    ]);
    modal.innerHTML += `
      <div class="grid-sidebar" style="grid-template-columns:200px 1fr">
        <img src="${esc(doctor.photo)}" alt="" style="border-radius:8px">
        <div>
          <span class="badge">${esc(doctor.specialty_name)}</span>
          <h2>${esc(doctor.full_name)}</h2>
          <p>${esc(doctor.bio)}</p>
          <p class="muted small">Приём: ${workDays(doctor.work_days)}, ${doctor.work_start.slice(0, 5)}–${doctor.work_end.slice(0, 5)} · кабинет ${esc(doctor.cabinet)}</p>
          <p>${stars(doctor.rating)} ${doctor.rating ? doctor.rating.toFixed(1) : ''}</p>
          <a class="btn" href="cabinet.html?doctor=${doctor.id}#book">Записаться</a>
        </div>
      </div>
      <h3 style="margin-top:20px">Отзывы пациентов</h3>
      ${reviews.results.length ? reviews.results.map((r) => `
        <div class="board-item">
          ${stars(r.rating)} <span class="muted small">${esc(r.patient_name)}, ${formatDate(r.date)}</span>
          ${r.review ? `<div>${esc(r.review)}</div>` : ''}
        </div>`).join('') : '<p class="muted">Отзывов пока нет</p>'}`;
    modal.querySelector('.loading').remove();
  } catch (err) {
    modal.innerHTML = errorBox(err);
  }
}

$('#list').addEventListener('click', (e) => {
  const btn = e.target.closest('[data-reviews]');
  if (btn) showDoctor(btn.dataset.reviews);
});
search.addEventListener('input', debounce(() => load()));
specialty.addEventListener('change', () => load());
ordering.addEventListener('change', () => load());

loadSpecialties().finally(() => load());

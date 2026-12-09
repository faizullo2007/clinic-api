import { api } from '../core/api.js';
import { getUser, refreshProfile, requireAuth, ROLE_NAMES } from '../core/auth.js';
import { saveUser } from '../core/session.js';
import {
  $, STATUS_BADGE, closeModal, dayMonth, empty, errorBox, esc, formData, formatDate,
  loading, openModal, renderPagination, showFormErrors, stars, toast, today,
} from '../ui/components.js';
import { renderLayout } from '../ui/layout.js';
import { bindSlots, renderSlots } from '../ui/slots.js';

function renderProfile(user) {
  $('#profile').innerHTML = `
    <h2>${esc(user.full_name || user.username)}</h2>
    <p><span class="badge">${ROLE_NAMES[user.role]}</span></p>
    <dl>
      <dt>Логин</dt><dd>${esc(user.username)}</dd>
      <dt>Email</dt><dd>${esc(user.email)}</dd>
      <dt>Телефон</dt><dd>${esc(user.phone || '—')}</dd>
      <dt>Рождение</dt><dd>${user.birth_date ? formatDate(user.birth_date) : '—'}</dd>
      <dt>С нами с</dt><dd>${formatDate(user.date_joined)}</dd>
    </dl>
    <button class="btn btn-outline btn-block" id="edit-profile">Редактировать профиль</button>`;
  $('#edit-profile').addEventListener('click', () => editProfile(user));
}

async function initProfile() {
  renderProfile(getUser());
  try {
    renderProfile(await refreshProfile());
  } catch (err) {
    toast(err.message, 'error');
  }
}

function editProfile(user) {
  const modal = openModal(`
    <h2>Редактирование профиля</h2>
    <form class="form" id="profile-form">
      <div class="form-row">
        <label>Имя <input name="first_name" value="${esc(user.first_name)}" required></label>
        <label>Фамилия <input name="last_name" value="${esc(user.last_name)}" required></label>
      </div>
      <label>Email <input name="email" type="email" value="${esc(user.email)}" required></label>
      <div class="form-row">
        <label>Телефон <input name="phone" value="${esc(user.phone)}"></label>
        <label>Дата рождения <input name="birth_date" type="date" value="${esc(user.birth_date || '')}"></label>
      </div>
      <button class="btn">Сохранить</button>
    </form>`);
  modal.querySelector('form').addEventListener('submit', async (e) => {
    e.preventDefault();
    try {
      const updated = await api.patch('/auth/me/', formData(e.target));
      saveUser(updated);
      renderProfile(updated);
      closeModal();
      toast('Профиль сохранён', 'success');
    } catch (err) {
      showFormErrors(e.target, err);
    }
  });
}

async function initBooking() {
  const form = $('#book-form');
  const specSelect = $('#book-specialty');
  const doctorSelect = $('#book-doctor');
  const dateInput = $('#book-date');
  const slotsBox = $('#book-slots');
  const submit = $('#book-submit');
  let selectedTime = null;

  const selectTime = (time) => {
    selectedTime = time;
    submit.disabled = !time;
  };
  const updateSlots = () => renderSlots(slotsBox, doctorSelect.value, dateInput.value, selectTime);

  dateInput.min = today();
  dateInput.value = today();
  bindSlots(slotsBox, selectTime);

  async function loadDoctors(preselect) {
    const params = new URLSearchParams({ page_size: 100 });
    if (specSelect.value) params.set('specialty', specSelect.value);
    const data = await api.get(`/doctors/?${params}`);
    doctorSelect.innerHTML = data.results
      .map((d) => `<option value="${d.id}">${esc(d.full_name)} — ${esc(d.specialty_name)}</option>`).join('');
    if (preselect) doctorSelect.value = preselect;
    updateSlots();
  }

  try {
    const specs = await api.get('/specialties/');
    specSelect.innerHTML += specs.map((s) => `<option value="${s.id}">${esc(s.name)}</option>`).join('');

    await loadDoctors(new URLSearchParams(location.search).get('doctor'));
  } catch (err) {
    slotsBox.innerHTML = errorBox(err);
  }

  specSelect.addEventListener('change', () => loadDoctors());
  doctorSelect.addEventListener('change', updateSlots);
  dateInput.addEventListener('change', updateSlots);

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    submit.disabled = true;
    try {
      const data = formData(form);
      await api.post('/appointments/', { ...data, time: selectedTime });
      toast('Вы записаны на приём!', 'success');
      form.reason.value = '';
      updateSlots();
      showTab('upcoming');
    } catch (err) {
      showFormErrors(form, err);
      submit.disabled = false;
    }
  });
}

let currentPeriod = 'upcoming';
let cache = {};

function initAppointments() {
  document.querySelectorAll('.tab').forEach((tab) =>
    tab.addEventListener('click', () => showTab(tab.dataset.period)));
  $('#appointments').addEventListener('click', onAppointmentAction);
  loadAppointments();
}

function showTab(period) {
  currentPeriod = period;
  document.querySelectorAll('.tab').forEach((t) => t.classList.toggle('active', t.dataset.period === period));
  loadAppointments();
}

function appointmentItem(a) {
  const d = dayMonth(a.date);
  let actions = '';
  if (a.can_cancel) {
    actions = `<button class="btn btn-sm btn-outline" data-edit="${a.id}">Изменить</button>
               <button class="btn btn-sm btn-danger" data-cancel="${a.id}">Отменить</button>`;
  } else if (a.can_rate) {
    actions = `<button class="btn btn-sm" data-rate="${a.id}">Оценить приём</button>`;
  } else if (a.rating) {
    actions = `<div>${stars(a.rating)}</div>`;
  }
  return `
    <div class="appt">
      <div class="appt-date"><strong>${d.day}</strong>${d.month}<div class="muted small">${d.weekday}, ${a.time}</div></div>
      <div class="appt-main">
        <strong>${esc(a.doctor_name)}</strong>
        <div class="muted small">${esc(a.specialty)} · кабинет ${esc(a.cabinet || '—')}</div>
        <div>${esc(a.reason)}</div>
        ${a.review ? `<div class="muted small">Ваш отзыв: «${esc(a.review)}»</div>` : ''}
      </div>
      <div class="appt-actions">
        <span class="${STATUS_BADGE[a.status]}">${esc(a.status_display)}</span>
        ${actions}
      </div>
    </div>`;
}

async function loadAppointments(page = 1) {
  const box = $('#appointments');
  box.innerHTML = loading();
  try {
    const data = await api.get(`/appointments/?period=${currentPeriod}&page=${page}`);
    cache = Object.fromEntries(data.results.map((a) => [a.id, a]));
    box.innerHTML = data.results.length
      ? data.results.map(appointmentItem).join('')
      : empty(currentPeriod === 'upcoming' ? 'Предстоящих записей нет' : 'История посещений пуста');
    renderPagination($('#pagination'), data, loadAppointments);
  } catch (err) {
    box.innerHTML = errorBox(err);
  }
}

function onAppointmentAction(e) {
  const btn = e.target.closest('button');
  if (!btn) return;
  if (btn.dataset.cancel) cancelAppointment(btn.dataset.cancel);
  if (btn.dataset.edit) editAppointment(cache[btn.dataset.edit]);
  if (btn.dataset.rate) rateAppointment(cache[btn.dataset.rate]);
}

async function cancelAppointment(id) {
  if (!confirm('Отменить запись на приём?')) return;
  try {
    await api.delete(`/appointments/${id}/`);
    toast('Запись отменена', 'success');
    loadAppointments();
  } catch (err) {
    toast(err.message, 'error');
  }
}

function editAppointment(a) {
  let newTime = null;
  const modal = openModal(`
    <h2>Изменить запись</h2>
    <p class="muted">${esc(a.doctor_name)} · сейчас: ${formatDate(a.date)}, ${a.time}</p>
    <form class="form">
      <label>Новая дата <input type="date" name="date" value="${a.date}" min="${today()}"></label>
      <div class="slots" id="edit-slots"></div>
      <label>Причина посещения <textarea name="reason">${esc(a.reason)}</textarea></label>
      <button class="btn">Сохранить</button>
    </form>`);
  const form = modal.querySelector('form');
  const slots = modal.querySelector('#edit-slots');
  const update = () => renderSlots(slots, a.doctor, form.date.value, (t) => { newTime = t; });
  bindSlots(slots, (t) => { newTime = t; });
  form.date.addEventListener('change', update);
  update();

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const changes = { reason: form.reason.value };
    if (newTime) Object.assign(changes, { date: form.date.value, time: newTime });
    try {
      await api.patch(`/appointments/${a.id}/`, changes);
      closeModal();
      toast('Запись изменена', 'success');
      loadAppointments();
    } catch (err) {
      showFormErrors(form, err);
    }
  });
}

function rateAppointment(a) {
  let rating = 0;
  const modal = openModal(`
    <h2>Оценить приём</h2>
    <p class="muted">${esc(a.doctor_name)}, ${formatDate(a.date)}</p>
    <form class="form">
      <div class="rating-input">${[1, 2, 3, 4, 5].map((n) => `<button type="button" data-value="${n}">★</button>`).join('')}</div>
      <label>Отзыв (необязательно) <textarea name="review" placeholder="Что понравилось или нет?"></textarea></label>
      <button class="btn" disabled>Отправить</button>
    </form>`);
  const form = modal.querySelector('form');
  const submit = form.querySelector('.btn');
  modal.querySelector('.rating-input').addEventListener('click', (e) => {
    const star = e.target.closest('button');
    if (!star) return;
    rating = Number(star.dataset.value);
    modal.querySelectorAll('.rating-input button')
      .forEach((b) => b.classList.toggle('on', Number(b.dataset.value) <= rating));
    submit.disabled = false;
  });
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    try {
      await api.post(`/appointments/${a.id}/rate/`, { rating, review: form.review.value });
      closeModal();
      toast('Спасибо за оценку!', 'success');
      loadAppointments();
    } catch (err) {
      toast(err.message, 'error');
    }
  });
}

if (requireAuth()) {
  renderLayout();
  initProfile();
  initBooking();
  initAppointments();
}

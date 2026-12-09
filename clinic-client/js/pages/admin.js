import { ADMIN_URL } from '../config.js';
import { api } from '../core/api.js';
import { getUser, requireRole, ROLE_NAMES } from '../core/auth.js';
import {
  $, STATUS_BADGE, debounce, empty, errorBox, esc, formData, formatDate, formatDateTime,
  loading, openModal, renderPagination, showFormErrors, stars, toast,
} from '../ui/components.js';
import { renderLayout } from '../ui/layout.js';

const STATUSES = { scheduled: 'Запланирован', completed: 'Состоялся', no_show: 'Не пришёл' };

const TABS = {
  summary: { title: 'Сводка', roles: ['superadmin', 'reception'], render: renderSummary },
  appointments: { title: 'Записи', roles: ['superadmin', 'reception'], render: renderAppointments },
  patients: { title: 'Пациенты', roles: ['superadmin', 'reception'], render: renderPatients },
  doctors: { title: 'Врачи', roles: ['superadmin', 'reception'], render: renderDoctors },
  ratings: { title: 'Оценки', roles: ['superadmin', 'reception'], render: renderRatings },
  announcements: { title: 'Объявления', roles: ['superadmin', 'content'], render: renderAnnouncements },
  content: { title: 'Контент сайта', roles: ['superadmin', 'content'], render: renderContentInfo },
};

const panel = $('#panel');

if (requireRole(['superadmin', 'reception', 'content'])) {
  renderLayout();
  const { role } = getUser();
  $('#role').textContent = ROLE_NAMES[role];

  const available = Object.entries(TABS).filter(([, tab]) => tab.roles.includes(role));
  $('#tabs').innerHTML = available
    .map(([key, tab]) => `<button class="tab" data-tab="${key}">${tab.title}</button>`).join('');
  $('#tabs').addEventListener('click', (e) => {
    const btn = e.target.closest('.tab');
    if (btn) openTab(btn.dataset.tab);
  });
  openTab(location.hash.slice(1) in TABS ? location.hash.slice(1) : available[0][0]);
}

function openTab(key) {
  if (!$(`.tab[data-tab="${key}"]`)) return;
  document.querySelectorAll('.tab').forEach((t) => t.classList.toggle('active', t.dataset.tab === key));
  history.replaceState(null, '', `#${key}`);
  panel.innerHTML = loading();
  TABS[key].render().catch((err) => { panel.innerHTML = errorBox(err); });
}

function table(items, columns, { rowAttr = () => '' } = {}) {
  if (!items.length) return empty('Записей нет');
  return `
    <div class="table-wrap"><table>
      <thead><tr>${columns.map(([title]) => `<th>${title}</th>`).join('')}</tr></thead>
      <tbody>${items.map((item) => `<tr ${rowAttr(item)}>${columns.map(([, cell]) => `<td>${cell(item)}</td>`).join('')}</tr>`).join('')}</tbody>
    </table></div>`;
}

const historyColumns = (withPatient, withDoctor) => [
  ['Дата', (a) => `${formatDate(a.date)}, ${a.time}`],
  ...(withPatient ? [['Пациент', (a) => esc(a.patient_name)]] : []),
  ...(withDoctor ? [['Врач', (a) => `${esc(a.doctor_name)}<div class="muted small">${esc(a.specialty)}</div>`]] : []),
  ['Причина', (a) => esc(a.reason)],
  ['Статус', (a) => `<span class="${STATUS_BADGE[a.status]}">${esc(a.status_display)}</span>`],
  ['Оценка', (a) => (a.rating ? stars(a.rating) : '—')],
];

async function showHistory(title, path, columns) {
  const modal = openModal(loading(), { wide: true });
  const data = await api.get(`${path}?page_size=50`);
  modal.innerHTML += `<h2>${esc(title)}</h2><p class="muted">Всего приёмов: ${data.count}</p>${table(data.results, columns)}`;
  modal.querySelector('.loading').remove();
}

async function renderSummary() {
  const s = await api.get('/appointments/stats/');
  panel.innerHTML = `
    <div class="stat-cards">
      <div class="stat"><span class="muted">Всего записей</span><strong>${s.total}</strong></div>
      <div class="stat"><span class="muted">Сегодня</span><strong>${s.today}</strong></div>
      <div class="stat"><span class="muted">Предстоящие</span><strong>${s.upcoming}</strong></div>
      <div class="stat"><span class="muted">Средняя оценка</span><strong>${s.average_rating ? s.average_rating.toFixed(2) : '—'}</strong></div>
    </div>
    <h2>Загрузка врачей</h2>
    ${table(s.by_doctor, [
      ['Врач', (d) => esc(d.doctor)],
      ['Приёмов', (d) => d.total],
      ['Средняя оценка', (d) => (d.avg_rating ? `${stars(d.avg_rating)} ${d.avg_rating}` : '—')],
    ])}`;
}

async function renderAppointments() {
  const doctors = await api.get('/doctors/?page_size=100');
  panel.innerHTML = `
    <div class="toolbar">
      <input type="search" id="f-search" placeholder="Пациент, врач, причина…">
      <select id="f-doctor"><option value="">Все врачи</option>
        ${doctors.results.map((d) => `<option value="${d.id}">${esc(d.full_name)}</option>`).join('')}</select>
      <select id="f-status"><option value="">Все статусы</option>
        ${Object.entries(STATUSES).map(([v, t]) => `<option value="${v}">${t}</option>`).join('')}</select>
      <input type="date" id="f-date">
    </div>
    <div id="a-table"></div>
    <div class="pagination" id="a-pages"></div>`;

  const load = async (page = 1) => {
    const params = new URLSearchParams({ page, page_size: 10 });
    [['search', '#f-search'], ['doctor', '#f-doctor'], ['status', '#f-status'], ['date', '#f-date']]
      .forEach(([key, sel]) => $(sel).value && params.set(key, $(sel).value));
    const data = await api.get(`/appointments/?${params}`);
    $('#a-table').innerHTML = table(data.results, [
      ['Дата', (a) => `${formatDate(a.date)}<div class="muted small">${a.time}</div>`],
      ['Пациент', (a) => esc(a.patient_name)],
      ['Врач', (a) => esc(a.doctor_name)],
      ['Причина', (a) => esc(a.reason)],
      ['Статус', (a) => `<select data-status="${a.id}">${Object.entries(STATUSES)
        .map(([v, t]) => `<option value="${v}" ${v === a.status ? 'selected' : ''}>${t}</option>`).join('')}</select>`],
      ['Оценка', (a) => (a.rating ? stars(a.rating) : '—')],
      ['', (a) => `<button class="btn btn-sm btn-danger" data-delete="${a.id}">Удалить</button>`],
    ]);
    renderPagination($('#a-pages'), data, load);
  };

  $('#a-table').addEventListener('change', async (e) => {
    const id = e.target.dataset.status;
    if (!id) return;
    try {
      await api.patch(`/appointments/${id}/`, { status: e.target.value });
      toast('Статус обновлён', 'success');
    } catch (err) { toast(err.message, 'error'); }
  });
  $('#a-table').addEventListener('click', async (e) => {
    const id = e.target.dataset.delete;
    if (!id || !confirm('Удалить запись пациента?')) return;
    try {
      await api.delete(`/appointments/${id}/`);
      toast('Запись удалена', 'success');
      load();
    } catch (err) { toast(err.message, 'error'); }
  });
  $('#f-search').addEventListener('input', debounce(() => load()));
  ['#f-doctor', '#f-status', '#f-date'].forEach((sel) => $(sel).addEventListener('change', () => load()));
  await load();
}

async function renderPatients() {
  panel.innerHTML = `
    <div class="toolbar"><input type="search" id="p-search" placeholder="Поиск по ФИО, телефону, email…">
      <span class="muted small">Нажмите на пациента, чтобы открыть историю посещений</span></div>
    <div id="p-table"></div><div class="pagination" id="p-pages"></div>`;

  const load = async (page = 1) => {
    const data = await api.get(`/patients/?page=${page}&page_size=10&search=${encodeURIComponent($('#p-search').value)}`);
    $('#p-table').innerHTML = table(data.results, [
      ['ФИО', (p) => `<strong>${esc(p.full_name || p.username)}</strong>`],
      ['Телефон', (p) => esc(p.phone || '—')],
      ['Email', (p) => esc(p.email)],
      ['Дата рождения', (p) => (p.birth_date ? formatDate(p.birth_date) : '—')],
      ['Приёмов', (p) => p.appointments_count],
    ], { rowAttr: (p) => `class="clickable" data-patient="${p.id}" data-name="${esc(p.full_name)}"` });
    renderPagination($('#p-pages'), data, load);
  };

  $('#p-table').addEventListener('click', (e) => {
    const row = e.target.closest('[data-patient]');
    if (row) {
      showHistory(`История посещений: ${row.dataset.name}`, `/patients/${row.dataset.patient}/history/`,
        historyColumns(false, true)).catch((err) => toast(err.message, 'error'));
    }
  });
  $('#p-search').addEventListener('input', debounce(() => load()));
  await load();
}

async function renderDoctors() {
  const data = await api.get('/doctors/?page_size=100');
  panel.innerHTML = `
    <p class="muted small">Нажмите на врача, чтобы открыть историю его приёмов.
      Редактировать список врачей может контент-менеджер.</p>
    ${table(data.results, [
      ['Врач', (d) => `<strong>${esc(d.full_name)}</strong>`],
      ['Специальность', (d) => esc(d.specialty_name)],
      ['Кабинет', (d) => esc(d.cabinet)],
      ['Рейтинг', (d) => `${stars(d.rating)} ${d.rating ? d.rating.toFixed(1) : ''}`],
      ['Отзывов', (d) => d.reviews_count],
    ], { rowAttr: (d) => `class="clickable" data-doctor="${d.id}" data-name="${esc(d.full_name)}"` })}`;

  panel.querySelector('table')?.addEventListener('click', (e) => {
    const row = e.target.closest('[data-doctor]');
    if (row) {
      showHistory(`Приёмы врача: ${row.dataset.name}`, `/doctors/${row.dataset.doctor}/history/`,
        historyColumns(true, false)).catch((err) => toast(err.message, 'error'));
    }
  });
}

async function renderRatings() {
  panel.innerHTML = '<div id="r-table"></div><div class="pagination" id="r-pages"></div>';
  const load = async (page = 1) => {
    const data = await api.get(`/appointments/?rated=true&ordering=-date&page=${page}&page_size=10`);
    $('#r-table').innerHTML = table(data.results, [
      ['Дата', (a) => formatDate(a.date)],
      ['Врач', (a) => esc(a.doctor_name)],
      ['Пациент', (a) => esc(a.patient_name)],
      ['Оценка', (a) => stars(a.rating)],
      ['Отзыв', (a) => esc(a.review || '—')],
    ]);
    renderPagination($('#r-pages'), data, load);
  };
  await load();
}

async function renderAnnouncements() {
  panel.innerHTML = `
    <div class="grid-sidebar">
      <form class="card form card-body" id="ann-form">
        <h3>Новое объявление</h3>
        <label>Заголовок <input name="title" required></label>
        <label>Текст <textarea name="text" required></textarea></label>
        <label class="checkbox"><input type="checkbox" name="is_important"> Важное</label>
        <button class="btn">Опубликовать</button>
      </form>
      <div><div id="ann-table"></div><div class="pagination" id="ann-pages"></div></div>
    </div>`;

  const load = async (page = 1) => {
    const data = await api.get(`/announcements/?page=${page}&page_size=8`);
    $('#ann-table').innerHTML = table(data.results, [
      ['Объявление', (a) => `<strong>${esc(a.title)}</strong>${a.is_important ? ' <span class="badge badge-warning">важно</span>' : ''}
        <div class="muted small">${esc(a.text)}</div>`],
      ['Создано', (a) => formatDateTime(a.created_at)],
      ['Опубликовано', (a) => `<input type="checkbox" data-publish="${a.id}" ${a.is_published ? 'checked' : ''}>`],
      ['', (a) => `<button class="btn btn-sm btn-danger" data-delete="${a.id}">Удалить</button>`],
    ]);
    renderPagination($('#ann-pages'), data, load);
  };

  $('#ann-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = { ...formData(e.target), is_important: e.target.is_important.checked };
    try {
      await api.post('/announcements/', data);
      e.target.reset();
      toast('Объявление добавлено', 'success');
      load();
    } catch (err) { showFormErrors(e.target, err); }
  });
  $('#ann-table').addEventListener('change', async (e) => {
    const id = e.target.dataset.publish;
    if (!id) return;
    try {
      await api.patch(`/announcements/${id}/`, { is_published: e.target.checked });
      toast(e.target.checked ? 'Опубликовано' : 'Снято с публикации', 'success');
    } catch (err) { toast(err.message, 'error'); }
  });
  $('#ann-table').addEventListener('click', async (e) => {
    const id = e.target.dataset.delete;
    if (!id || !confirm('Удалить объявление?')) return;
    try {
      await api.delete(`/announcements/${id}/`);
      load();
    } catch (err) { toast(err.message, 'error'); }
  });
  await load();
}

async function renderContentInfo() {
  panel.innerHTML = `
    <div class="card"><div class="card-body">
      <h2>Врачи, события, акции и альбом</h2>
      <p>Для загрузки фотографий и редактирования карточек используйте админ-панель Django —
        там доступны все поля и загрузка изображений. Права выданы группе «Контент-менеджер».</p>
      <a class="btn" href="${ADMIN_URL}" target="_blank">Открыть Django admin</a>
    </div></div>`;
}

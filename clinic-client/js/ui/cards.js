import { esc, formatDate, formatDateTime, stars } from './components.js';

const placeholder = 'data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 3"><rect width="4" height="3" fill="%23e4e2dc"/></svg>';

export function doctorCard(d) {
  return `
    <article class="card doctor-card">
      <img class="card-img" src="${esc(d.photo || placeholder)}" alt="${esc(d.full_name)}">
      <div class="card-body">
        <span class="badge">${esc(d.specialty_name)}</span>
        <h3>${esc(d.full_name)}</h3>
        <div class="muted small">Стаж ${d.experience_years} лет · кабинет ${esc(d.cabinet || '—')}</div>
        <div>${stars(d.rating)} <span class="muted small">${d.reviews_count ? `(${d.reviews_count})` : ''}</span></div>
        <div class="actions">
          <a class="btn btn-sm" href="cabinet.html?doctor=${d.id}#book">Записаться</a>
          <button class="btn btn-sm btn-outline" data-reviews="${d.id}">Подробнее</button>
        </div>
      </div>
    </article>`;
}

export function eventCard(e) {
  return `
    <article class="card">
      <img class="card-img" src="${esc(e.image || placeholder)}" alt="">
      <div class="card-body">
        <div class="muted small">📅 ${formatDateTime(e.event_date)}${e.place ? ` · ${esc(e.place)}` : ''}</div>
        <h3>${esc(e.title)}</h3>
        <p class="muted">${esc(e.description)}</p>
      </div>
    </article>`;
}

export function promoCard(p) {
  return `
    <article class="card relative">
      <span class="promo-discount">−${p.discount}%</span>
      <img class="card-img" src="${esc(p.image || placeholder)}" alt="">
      <div class="card-body">
        <h3>${esc(p.title)}</h3>
        <p class="muted">${esc(p.description)}</p>
        <span class="badge badge-warning">до ${formatDate(p.valid_until)}</span>
      </div>
    </article>`;
}

export function announcementItem(a) {
  return `
    <div class="board-item ${a.is_important ? 'important' : ''}">
      <div class="muted small">${formatDate(a.created_at)}${a.is_important ? ' · <b>важно</b>' : ''}</div>
      <strong>${esc(a.title)}</strong>
      <div>${esc(a.text)}</div>
    </div>`;
}

import { api } from '../core/api.js';
import { announcementItem, eventCard, promoCard } from '../ui/cards.js';
import { $, empty, errorBox, esc, loading } from '../ui/components.js';
import { renderLayout } from '../ui/layout.js';

renderLayout();

async function fill(selector, path, render, emptyText) {
  const box = $(selector);
  box.innerHTML = loading();
  try {
    const data = await api.get(path);
    const items = data.results ?? data;
    box.innerHTML = items.length ? items.map(render).join('') : empty(emptyText);
    return data;
  } catch (err) {
    box.innerHTML = errorBox(err);
    return null;
  }
}

fill('#specialties', '/specialties/',
  (s) => `<a class="spec-chip" href="doctors.html?specialty=${s.id}">${esc(s.name)} <span class="muted">· ${s.doctors_count}</span></a>`,
  'Направления пока не добавлены')
  .then((specs) => {
    if (!specs) return;
    $('#stat-specs').textContent = specs.length;
    $('#stat-doctors').textContent = specs.reduce((sum, s) => sum + s.doctors_count, 0);
  });

fill('#announcements', '/announcements/?page_size=4', announcementItem, 'Объявлений нет');
fill('#events', '/events/?upcoming=true&page_size=2', eventCard, 'Ближайших событий нет');
fill('#promotions', '/promotions/?active=true&page_size=3', promoCard, 'Сейчас акций нет');

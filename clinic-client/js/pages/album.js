import { $, esc, openModal } from '../ui/components.js';
import { createList } from '../ui/list.js';
import { renderLayout } from '../ui/layout.js';

renderLayout();

const load = createList({
  endpoint: '/album/',
  emptyText: 'Фотографий пока нет',
  render: (photo) => `
    <figure class="album-item" data-src="${esc(photo.image)}" data-title="${esc(photo.description || photo.title)}" style="margin:0">
      <img src="${esc(photo.image)}" alt="${esc(photo.title)}" loading="lazy">
      <p>${esc(photo.title)}</p>
    </figure>`,
});

$('#list').addEventListener('click', (e) => {
  const item = e.target.closest('.album-item');
  if (!item) return;
  openModal(`<div class="lightbox"><img src="${item.dataset.src}" alt=""><p>${item.dataset.title}</p></div>`, { wide: true });
});

load();

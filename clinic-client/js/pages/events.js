import { eventCard } from '../ui/cards.js';
import { $ } from '../ui/components.js';
import { createList } from '../ui/list.js';
import { renderLayout } from '../ui/layout.js';

renderLayout();

const upcoming = $('#upcoming');
const load = createList({
  endpoint: '/events/',
  render: eventCard,
  emptyText: 'Событий нет',
  getParams: () => (upcoming.checked ? { upcoming: 'true' } : {}),
});

upcoming.addEventListener('change', () => load());
load();

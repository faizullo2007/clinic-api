import { promoCard } from '../ui/cards.js';
import { $ } from '../ui/components.js';
import { createList } from '../ui/list.js';
import { renderLayout } from '../ui/layout.js';

renderLayout();

const active = $('#active');
const load = createList({
  endpoint: '/promotions/',
  render: promoCard,
  emptyText: 'Акций нет',
  getParams: () => (active.checked ? { active: 'true' } : {}),
});

active.addEventListener('change', () => load());
load();

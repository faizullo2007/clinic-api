import { api } from '../core/api.js';
import { $, empty, errorBox, loading, renderPagination } from './components.js';

export function createList({ endpoint, render, getParams = () => ({}), emptyText, onRender }) {
  const list = $('#list');
  const pagination = $('#pagination');

  async function load(page = 1) {
    list.innerHTML = loading();
    const params = new URLSearchParams({ page, ...getParams() });
    try {
      const data = await api.get(`${endpoint}?${params}`);
      list.innerHTML = data.results.length ? data.results.map(render).join('') : empty(emptyText);
      renderPagination(pagination, data, load);
      onRender?.(data.results);
    } catch (err) {
      list.innerHTML = errorBox(err);
    }
  }

  return load;
}

import { api } from '../core/api.js';
import { errorBox, esc } from './components.js';

export async function renderSlots(box, doctorId, date, onSelect) {
  onSelect(null);
  if (!doctorId || !date) {
    box.innerHTML = '<span class="muted small">Выберите врача и дату</span>';
    return;
  }
  box.innerHTML = '<span class="muted small">Загрузка…</span>';
  try {
    const data = await api.get(`/doctors/${doctorId}/slots/?date=${date}`);
    if (!data.works) {
      box.innerHTML = '<span class="muted small">В этот день врач не принимает — выберите другую дату</span>';
    } else if (!data.slots.length) {
      box.innerHTML = '<span class="muted small">Свободного времени нет</span>';
    } else {
      box.innerHTML = data.slots.map((t) => `<button type="button" class="slot" data-time="${esc(t)}">${esc(t)}</button>`).join('');
    }
  } catch (err) {
    box.innerHTML = errorBox(err);
  }
}

export function bindSlots(box, onSelect) {
  box.addEventListener('click', (e) => {
    const slot = e.target.closest('.slot');
    if (!slot) return;
    box.querySelectorAll('.slot').forEach((el) => el.classList.remove('selected'));
    slot.classList.add('selected');
    onSelect(slot.dataset.time);
  });
}

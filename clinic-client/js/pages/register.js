import { register } from '../core/auth.js';
import { $, formData, showFormErrors, toast } from '../ui/components.js';
import { renderLayout } from '../ui/layout.js';

renderLayout();

$('#form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const button = e.target.querySelector('button');
  button.disabled = true;
  try {
    await register(formData(e.target));
    toast('Регистрация прошла успешно', 'success');
    location.href = 'cabinet.html';
  } catch (err) {
    showFormErrors(e.target, err);
    button.disabled = false;
  }
});

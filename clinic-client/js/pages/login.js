import { isLoggedIn, login } from '../core/auth.js';
import { $, formData, toast } from '../ui/components.js';
import { renderLayout } from '../ui/layout.js';

renderLayout();

const next = new URLSearchParams(location.search).get('next');
if (isLoggedIn()) location.href = next || 'cabinet.html';

$('#form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const button = e.target.querySelector('button');
  button.disabled = true;
  try {
    const { username, password } = formData(e.target);
    const user = await login(username, password);

    location.href = next || (user.role === 'patient' ? 'cabinet.html' : 'admin.html');
  } catch (err) {
    toast(err.status === 401 ? 'Неверный логин или пароль' : err.message, 'error');
    button.disabled = false;
  }
});

import { ADMIN_URL } from '../config.js';
import { getUser, isLoggedIn, isStaff, logout } from '../core/auth.js';
import { esc } from './components.js';

const LINKS = [
  ['index.html', 'Главная'],
  ['doctors.html', 'Врачи'],
  ['events.html', 'События'],
  ['promotions.html', 'Акции'],
  ['album.html', 'Альбом'],
];

export function renderLayout() {
  const page = location.pathname.split('/').pop() || 'index.html';
  const user = getUser();

  const nav = LINKS.map(([href, title]) =>
    `<a href="${href}" class="${href === page ? 'active' : ''}">${title}</a>`).join('');

  const userMenu = isLoggedIn()
    ? `${isStaff() ? `<a href="admin.html" class="${page === 'admin.html' ? 'active' : ''}">Админ-панель</a>` : ''}
       <a href="cabinet.html" class="${page === 'cabinet.html' ? 'active' : ''}">👤 ${esc(user.first_name || user.username)}</a>
       <a href="#" id="logout">Выйти</a>`
    : `<a href="login.html">Войти</a>
       <a href="register.html" class="btn btn-sm">Регистрация</a>`;

  document.getElementById('app-header').outerHTML = `
    <header class="header" id="header">
      <div class="container">
        <a href="index.html" class="logo"><span class="logo-mark">+</span>Клиника «Шифо»</a>
        <button class="burger" id="burger" aria-label="Меню">☰</button>
        <nav class="nav">${nav}</nav>
        <div class="user-menu">${userMenu}</div>
      </div>
    </header>`;

  document.getElementById('app-footer').outerHTML = `
    <footer class="footer">
      <div class="container">
        <span>© ${new Date().getFullYear()} Клиника «Шифо» · г. Душанбе, ул. Рудаки, 25</span>
        <span>+992 (37) 221-00-00 · Пн–Сб 8:00–18:00${isStaff() ? ` · <a href="${ADMIN_URL}" target="_blank">Django admin</a>` : ''}</span>
      </div>
    </footer>`;

  document.getElementById('burger').addEventListener('click', () =>
    document.getElementById('header').classList.toggle('open'));
  document.getElementById('logout')?.addEventListener('click', (e) => {
    e.preventDefault();
    logout();
  });
}

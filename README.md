<div align="center">

# Клиника «Шифо»

**REST API и веб-клиент для онлайн-записи пациентов к врачу**

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-3.18-A30000)
![JWT](https://img.shields.io/badge/Auth-JWT-000000?logo=jsonwebtokens)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-4169E1?logo=postgresql&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES_Modules-F7DF1E?logo=javascript&logoColor=black)

<img src="screenshots/home.png" alt="Главная страница" width="850">

</div>

---

## Содержание

- [О проекте](#о-проекте)
- [Скриншоты](#скриншоты)
- [Возможности](#возможности)
- [Роли и права доступа](#роли-и-права-доступа)
- [Технологии](#технологии)
- [Архитектура](#архитектура)
- [Структура проекта](#структура-проекта)
- [Установка и запуск](#установка-и-запуск)
- [Демо-аккаунты](#демо-аккаунты)
- [Документация API](#документация-api)
- [Бизнес-правила](#бизнес-правила)
- [Тестирование](#тестирование)

---

## О проекте

«Шифо» — сервис для записи в клинику. Пациент регистрируется, выбирает специалиста, свободное время и записывается на приём, а после визита ставит оценку врачу. Администраторы клиники с разными уровнями доступа работают с записями, пациентами, врачами и содержимым сайта.

| Каталог | Назначение |
|---|---|
| [`clinic-api/`](clinic-api) | Серверная часть — Django REST Framework |
| [`clinic-client/`](clinic-client) | Клиентская часть — HTML, CSS, JavaScript |

---

## Скриншоты

<table>
  <tr>
    <td align="center"><b>Врачи клиники</b><br><img src="screenshots/doctors.png" width="420"></td>
    <td align="center"><b>Личный кабинет</b><br><img src="screenshots/cabinet.png" width="420"></td>
  </tr>
  <tr>
    <td align="center"><b>Панель регистратуры</b><br><img src="screenshots/admin.png" width="420"></td>
    <td align="center"><b>Управление записями</b><br><img src="screenshots/admin-appointments.png" width="420"></td>
  </tr>
  <tr>
    <td align="center"><b>Акции</b><br><img src="screenshots/promotions.png" width="420"></td>
    <td align="center"><b>Альбом клиники</b><br><img src="screenshots/album.png" width="420"></td>
  </tr>
</table>

---

## Возможности

### Для пациента

| | Функция |
|---|---|
| ✔ | Регистрация и вход по JWT с автоматическим обновлением токена |
| ✔ | Личный кабинет с просмотром и редактированием профиля |
| ✔ | Запись на приём: специальность → врач → дата → **свободное время** → причина визита |
| ✔ | Перенос записи на другое время и изменение причины |
| ✔ | Отмена записи, если пациент не может прийти |
| ✔ | История посещений |
| ✔ | Оценка приёма от 1 до 5 звёзд с отзывом |
| ✔ | Каталог врачей: поиск, фильтр по специальности, сортировка по рейтингу и стажу |
| ✔ | Карточка врача с графиком работы и отзывами пациентов |
| ✔ | Доска объявлений, события, акции и фотоальбом клиники |

### Для администрации

| | Функция |
|---|---|
| ✔ | Сводка: количество записей, предстоящие приёмы, средняя оценка, загрузка врачей |
| ✔ | Список всех пациентов с поиском |
| ✔ | История посещений каждого пациента |
| ✔ | История приёмов каждого врача |
| ✔ | Все оценки и отзывы |
| ✔ | Смена статуса приёма и удаление записей |
| ✔ | Управление врачами, объявлениями, событиями, акциями и альбомом |
| ✔ | Django Admin с фильтрами, поиском, превью фотографий и массовыми действиями |

---

## Роли и права доступа

В системе три уровня администраторов. Права проверяются на уровне API (`permission_classes`) и в Django Admin (права групп).

| Действие | Пациент | Регистратура | Контент-менеджер | Главный админ |
|---|:---:|:---:|:---:|:---:|
| Записаться, перенести, отменить свою запись | ✔ | ✔ | ✔ | ✔ |
| Оценить свой приём | ✔ | ✔ | ✔ | ✔ |
| Список пациентов и их история | — | ✔ | — | ✔ |
| История приёмов врачей, оценки | — | ✔ | — | ✔ |
| Смена статуса и удаление любой записи | — | ✔ | — | ✔ |
| Редактирование врачей и специальностей | — | — | ✔ | ✔ |
| Объявления, события, акции, альбом | — | — | ✔ | ✔ |
| Управление пользователями | — | — | — | ✔ |

---

## Технологии

**Backend**

- Python 3.14, Django 6.1
- Django REST Framework 3.18 — `ModelViewSet`, `GenericViewSet`, `@action`, роутеры
- `djangorestframework-simplejwt` — JWT-аутентификация
- `django-cors-headers` — CORS
- PostgreSQL 18 + `psycopg 3`
- `python-dotenv` — конфигурация через `.env`
- Pillow — изображения

**Frontend**

- HTML5, CSS3 (CSS-переменные, Grid, Flexbox, адаптивная вёрстка)
- JavaScript (ES-модули, `fetch`, `async/await`) без фреймворков

---

## Архитектура

```mermaid
flowchart LR
    subgraph Client["clinic-client"]
        P[pages/*.js] --> UI[ui/*.js]
        P --> CORE[core/api.js<br>core/auth.js]
    end

    CORE -- "HTTP + JWT" --> R

    subgraph Server["clinic-api"]
        R[DefaultRouter<br>/api/v1/] --> U[users]
        R --> D[doctors]
        R --> A[appointments]
        R --> C[content]
    end

    U & D & A & C --> DB[(PostgreSQL)]
```

Каждое приложение регистрирует свои ViewSet'ы в собственном `SimpleRouter`, а в `clinic/urls.py` они объединяются в общий `DefaultRouter`, который также формирует корневую страницу API.

---

## Структура проекта

```
clinic-api/
├── clinic/                      настройки проекта
│   ├── settings.py
│   ├── urls.py                  общий роутер
│   ├── permissions.py           роли и права доступа
│   └── pagination.py
├── users/                       пользователи, регистрация, профиль, пациенты
│   └── management/commands/
│       └── seed.py              демо-данные
├── doctors/                     специальности, врачи, график, свободное время
├── appointments/                записи, оценки, статистика, тесты
├── content/                     объявления, события, акции, альбом
├── .env.example
└── requirements.txt

clinic-client/
├── index.html                   главная
├── doctors.html                 врачи
├── events.html                  события
├── promotions.html              акции
├── album.html                   альбом
├── login.html / register.html   вход и регистрация
├── cabinet.html                 личный кабинет
├── admin.html                   панель администратора
├── css/style.css
└── js/
    ├── config.js                адрес API
    ├── core/                    api.js, auth.js, session.js
    ├── ui/                      layout, cards, components, list, slots
    └── pages/                   логика каждой страницы
```

---

## Установка и запуск

### Требования

- Python 3.12+
- PostgreSQL 14+

### 1. База данных

```sql
CREATE DATABASE clinic_db;
```

### 2. Сервер

```bash
cd clinic-api
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Укажите в `.env` параметры подключения к PostgreSQL:

```env
SECRET_KEY=ваш_секретный_ключ
DEBUG=True
DATABASE_NAME=clinic_db
DATABASE_USER=postgres
DATABASE_PASSWORD=ваш_пароль
DATABASE_HOST=127.0.0.1
DATABASE_PORT=5432
ADMIN_URL=admin
```

Примените миграции, загрузите демо-данные и запустите сервер:

```bash
python manage.py migrate
python manage.py seed
python manage.py runserver
```

| Адрес | Что открывается |
|---|---|
| http://127.0.0.1:8000/api/v1/ | корень API |
| http://127.0.0.1:8000/admin/ | Django Admin |

### 3. Клиент

Клиент построен на ES-модулях, поэтому открывается через локальный сервер:

| Способ | Действие |
|---|---|
| VS Code | папка `clinic-client` → **Open with Live Server** |
| PyCharm | `index.html` → значок браузера в правом верхнем углу |
| Терминал | `cd clinic-client` → `python -m http.server 5500` |

Затем откройте http://127.0.0.1:5500

---

## Демо-аккаунты

Создаются командой `python manage.py seed`.

| Роль | Логин | Пароль |
|---|---|---|
| Главный администратор | `admin` | `Admin12345!` |
| Регистратура | `reception` | `Reception123!` |
| Контент-менеджер | `content` | `Content123!` |
| Пациент | `patient` | `Patient123!` |

---

## Документация API

Базовый адрес: `http://127.0.0.1:8000/api/v1/`
Для защищённых запросов передаётся заголовок `Authorization: Bearer <access_token>`.

### Аутентификация

| Метод | Эндпоинт | Описание | Доступ |
|---|---|---|---|
| `POST` | `/auth/register/` | Регистрация пациента | Все |
| `POST` | `/auth/login/` | Получение `access`, `refresh` и профиля | Все |
| `POST` | `/auth/refresh/` | Обновление `access`-токена | Все |
| `GET` `PUT` `PATCH` | `/auth/me/` | Профиль текущего пользователя | Авторизованные |

### Врачи

| Метод | Эндпоинт | Описание | Доступ |
|---|---|---|---|
| `GET` | `/specialties/` | Специальности | Все |
| `GET` | `/doctors/` | Список врачей | Все |
| `GET` | `/doctors/{id}/` | Карточка врача | Все |
| `GET` | `/doctors/{id}/slots/?date=YYYY-MM-DD` | Свободное время на дату | Все |
| `GET` | `/doctors/{id}/reviews/` | Оценки и отзывы | Все |
| `GET` | `/doctors/{id}/history/` | История приёмов | Регистратура |
| `POST` `PUT` `PATCH` `DELETE` | `/doctors/`, `/specialties/` | Редактирование | Контент-менеджер |

Параметры списка врачей: `?specialty=`, `?search=`, `?ordering=full_name|-experience_years|-rating`.

### Записи на приём

| Метод | Эндпоинт | Описание |
|---|---|---|
| `GET` | `/appointments/?period=upcoming` | Предстоящие записи |
| `GET` | `/appointments/?period=past` | История посещений |
| `POST` | `/appointments/` | Записаться на приём |
| `GET` | `/appointments/{id}/` | Детали записи |
| `PUT` `PATCH` | `/appointments/{id}/` | Перенос, изменение причины, смена статуса |
| `DELETE` | `/appointments/{id}/` | Отмена записи |
| `POST` | `/appointments/{id}/rate/` | Оценка приёма |
| `GET` | `/appointments/stats/` | Статистика (регистратура) |

Фильтры для регистратуры: `?patient=`, `?doctor=`, `?status=scheduled|completed|no_show`, `?date=`, `?rated=true`, `?search=`.

### Пациенты

| Метод | Эндпоинт | Описание | Доступ |
|---|---|---|---|
| `GET` | `/patients/?search=` | Все пациенты клиники | Регистратура |
| `GET` | `/patients/{id}/history/` | История посещений пациента | Регистратура |

### Контент сайта

| Метод | Эндпоинт | Описание |
|---|---|---|
| `GET` `POST` | `/announcements/` | Доска объявлений |
| `GET` `POST` | `/events/?upcoming=true` | События |
| `GET` `POST` | `/promotions/?active=true` | Акции |
| `GET` `POST` | `/album/` | Фотоальбом |
| `GET` `PUT` `PATCH` `DELETE` | `/<раздел>/{id}/` | Работа с отдельной записью |

Чтение доступно всем, изменение — контент-менеджеру.

### Примеры

**Вход**

```http
POST /api/v1/auth/login/
Content-Type: application/json

{
  "username": "patient",
  "password": "Patient123!"
}
```

```json
{
  "refresh": "eyJhbGciOiJIUzI1NiIs...",
  "access": "eyJhbGciOiJIUzI1NiIs...",
  "user": {
    "id": 4,
    "username": "patient",
    "full_name": "Алишер Набиев",
    "role": "patient"
  }
}
```

**Запись на приём**

```http
POST /api/v1/appointments/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "doctor": 1,
  "date": "2026-12-16",
  "time": "10:30",
  "reason": "Кашель и слабость уже неделю"
}
```

**Оценка приёма**

```http
POST /api/v1/appointments/7/rate/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "rating": 5,
  "review": "Очень внимательный врач"
}
```

**Формат списков с пагинацией**

```json
{
  "count": 18,
  "total_pages": 3,
  "current_page": 1,
  "next": "http://127.0.0.1:8000/api/v1/appointments/?page=2",
  "previous": null,
  "results": []
}
```

Размер страницы меняется параметром `?page_size=` (максимум 100).

---

## Бизнес-правила

- Записаться можно только на будущие дату и время.
- Время приёма должно попадать в рабочий день и часы врача.
- На одно время к врачу возможна только одна запись — это гарантирует и `UniqueConstraint` в базе данных.
- У пациента не может быть двух записей на одно и то же время.
- Прошедший приём нельзя отменить или перенести — он сохраняется в истории.
- Оценить можно только свой прошедший приём и только один раз.
- Статус приёма меняет только регистратура.
- Неактивные врачи и неопубликованный контент видны только администраторам.

---

## Тестирование

```bash
python manage.py test
```

Тесты покрывают регистрацию и вход, запись на приём, занятость времени, проверку графика врача, разграничение доступа, отмену записи, оценку приёма и расчёт свободного времени.

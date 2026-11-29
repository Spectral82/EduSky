# EduSky — LMS-система (бэкенд)

Бэкенд-часть платформы онлайн-обучения (SPA). Реализует CRUD для курсов и уроков, кастомную модель пользователя с авторизацией по email, API на Django REST Framework.

## Стек технологий

- Python 3.11
- Django 5.2.19
- Django REST Framework
- SQLite (для разработки)
- Git + GitHub (workflow: `main` → `develop` → `hw-*` ветки)

## Структура проекта

- `config/` — настройки, корневой `urls.py`, WSGI/ASGI.
- `users/` — кастомная модель `User` (наследник `AbstractBaseUser`), авторизация по email, профиль.
- `lms/` — курсы и уроки: модели, сериализаторы, вьюхи, роутинг API.

## Ветки и назначение

| Ветка | Назначение |

| `main` | Стабильная версия, релизы. |
| `develop` | Основная ветка разработки, накапливает готовые фичи. |
| `hw-task-01` | Текущая ветка домашнего задания — здесь ведётся разработка по ТЗ. |

> Для сдачи ДЗ делайте Pull Request из `hw-task-01` → `develop`.

## Возможности

- CRUD для курсов (через ViewSet) и уроков (через Generic-классы).
- Связь «один курс — много уроков» (ForeignKey с `related_name`).
- Кастомный пользователь: email (логин), телефон, город, аватарка.
- API с пагинацией и фильтрацией (Django Filter).

## Установка и запуск (Windows, PowerShell)

1. **Клонирование и переход в папку:**
   
   git clone https://github.com/Spectral82/EduSky.git
   cd EduSky
Создание и активация виртуального окружения:


python -m venv .venv
.\.venv\Scripts\Activate.ps1
Установка зависимостей:


pip install -r requirements.txt
Настройка переменных окружения:
Создайте файл .env в корне:

env
SECRET_KEY=вставь_свой_секретный_ключ
DEBUG=True
Миграции и суперпользователь:


python manage.py migrate
python manage.py createsuperuser
Запуск сервера:


python manage.py runserver
Сервер доступен по адресу: http://127.0.0.1:8000/.

На корневом URL (/) будет 404 — это ожидаемое поведение. Используйте API-эндпоинты или админку.

API эндпоинты
Курсы:

GET /api/courses/ — список курсов (с пагинацией).
POST /api/courses/ — создать курс.
GET/PUT/PATCH/DELETE /api/courses/{id}/ — работа с конкретным курсом.
Уроки:

GET /api/lessons/ — список уроков.
POST /api/lessons/create/ — создать урок.
GET/PUT/PATCH/DELETE /api/lessons/{id}/... — работа с уроком.
Админка: http://127.0.0.1:8000/admin/ (вход по email).

Работа с файлами и изображениями
Для загрузки картинок (превью, аватарки) используйте form-data в Postman (не raw JSON).
Папка media/ не хранится в Git — это пользовательские данные.
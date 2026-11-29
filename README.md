# EduSky — LMS-система для онлайн-обучения

Бэкенд-часть (SPA) платформы онлайн-обучения: пользователи могут
размещать свои курсы и уроки.

## Стек

- Python 3.11
- Django 5.2
- Django REST Framework
- SQLite (для разработки)

## Структура проекта

- `config/` — настройки проекта
- `users/` — кастомная модель пользователя (авторизация по email)
- `lms/` — курсы и уроки

## Возможности

- CRUD для курсов (ViewSets) и уроков (Generic-классы)
- Связь «курс — уроки» (один курс, много уроков)
- Кастомный пользователь: email, телефон, город, аватарка

## Установка и запуск

1. Клонировать репозиторий:

   git clone https://github.com/ТвойНик/EduSky.git
   cd EduSky
Создать и активировать виртуальное окружение:

python -m venv .venv
.\.venv\Scripts\Activate.ps1
Установить зависимости:

pip install -r requirements.txt
Создать файл .env в корне проекта:

env
SECRET_KEY=ваш_секретный_ключ
DEBUG=True
Применить миграции и создать суперпользователя:

python manage.py migrate
python manage.py createsuperuser
Запустить сервер:

python manage.py runserver
# Блогикум. Часть 2

Публикации, категории и местоположения хранятся в SQLite. Авторы — пользователи
Django. В админке «Блог» можно добавлять, редактировать и снимать с публикации
записи, категории и местоположения.

Главная показывает пять последних доступных записей. Запись видна, если она
опубликована, её дата уже наступила и категория опубликована. Скрытое или
отсутствующее местоположение отображается как «Планета Земля».

## Запуск в Windows CMD

Выполните из корня проекта с установленным Python 3.12:

```cmd
py -3.12 -m venv venv
venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python blogicum\manage.py migrate
python blogicum\manage.py loaddata db.json
python blogicum\manage.py createsuperuser
python blogicum\manage.py runserver 8002
```

Команда `createsuperuser` нужна для входа в админку. Для просмотра ленты хватит
миграций и загрузки фикстуры. Существующее настроенное окружение можно повторно
активировать через `venv\Scripts\activate.bat`.

- [Лента](http://127.0.0.1:8002/)
- [Админка](http://127.0.0.1:8002/admin/)

## Проверки

```cmd
python -m pytest
python -m flake8 blogicum
python blogicum\manage.py check
python blogicum\manage.py makemigrations --check --dry-run
```

## Где искать реализацию

- `blogicum/blog/models.py` — три модели блога и абстрактная модель с общими
  полями.
- `blogicum/blog/migrations/0001_initial.py` — создание таблиц.
- `blogicum/blog/admin.py` — регистрация моделей в админке.
- `blogicum/blog/views.py` — общий фильтр опубликованных записей и три
  представления.
- `blogicum/templates/` — рабочие шаблоны сайта.
- `db.json` — учебные записи с обезличенными авторами.

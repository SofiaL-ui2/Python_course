# Блогикум. Часть 3

Финальный проект курса. Пользователи могут регистрироваться, редактировать
профиль, публиковать записи с изображениями и оставлять комментарии. Автор
может изменить или удалить свой материал. Автор видит отложенные и скрытые
записи в собственном профиле. Лента, категории и профили показывают до десяти
записей на страницу.

## Запуск в Windows CMD

Выполните из корня проекта с Python 3.12:

```cmd
py -3.12 -m venv venv
venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python blogicum\manage.py migrate
python blogicum\manage.py loaddata db.json
python blogicum\manage.py runserver 8003
```

[Открыть сайт](http://127.0.0.1:8003/)

[Открыть админку](http://127.0.0.1:8003/admin/)

Загрузка `db.json` нужна только для демонстрационных данных. Для входа в
административную панель можно создать свою учётную запись командой `python
blogicum\manage.py createsuperuser`.

Повторный запуск в уже созданном окружении

```cmd
venv\Scripts\python.exe blogicum\manage.py runserver 8003
```

Письма сброса пароля сохраняются в `blogicum/sent_emails/`. Загруженные
изображения сохраняются в `blogicum/media/`.

## Проверка

```cmd
python -m pytest
python -m flake8 blogicum
python blogicum\manage.py check
python blogicum\manage.py makemigrations --check --dry-run
```

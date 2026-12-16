# Блогикум

Учебный проект первого спринта Django. Приложение `blog` показывает ленту из
трёх записей, полную запись по её ID и заголовок категории. Приложение `pages`
отвечает за страницы «О проекте» и «Правила».

## Запуск в Windows CMD

Выполните из папки, где лежит `requirements.txt`.

```cmd
python -m venv venv
venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python blogicum\manage.py runserver
```

[Открыть Блогикум](http://127.0.0.1:8000/). Остановить сервер можно сочетанием
Ctrl+C.

## Проверка

```cmd
python -m pytest
python blogicum\manage.py check
python -m flake8 blogicum
```

## Как открывается запись

Для адреса `/posts/1/` маршрут приложения `blog` передаёт целое число `1`
функции `post_detail`. Функция сравнивает его с полем `id` каждой записи и
передаёт найденный словарь в шаблон под именем `post`. Если записи с таким ID
нет, Django возвращает 404. Страницы используют общий шаблон `base.html` и
статику из прекода.

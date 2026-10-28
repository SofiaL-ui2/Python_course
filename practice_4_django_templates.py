# -*- coding: utf-8 -*-
"""Лекция 4. Шаблоны Django и работа с открытыми API.

Установка и запуск из папки с файлом (Python 3.12)
    python -m pip install "Django>=5.1,<6"
    python practice_4_django_templates.py
    python -m doctest -v practice_4_django_templates.py

Выберите 1 для поиска покемона, 2 для сайта или 3 для команды.
Для сайта откройте http://127.0.0.1:8010/ в браузере.
Карточка книги находится по адресу /book/. Остановка сервера — Ctrl+C.
Для загрузки сведений и фотографий нужен интернет.
"""

import json
import re
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from secrets import token_urlsafe
from urllib.request import Request, urlopen

import django
from django.apps import AppConfig
from django import conf
from django.core.management import call_command
from django.shortcuts import render
from django.urls import path

POKE_API = "https://pokeapi.co/api/v2/pokemon"
DOG_API = "https://dog.ceo/api"


def get_json(url, retry=True):
    """Выполнить GET и повторить его один раз при сетевом сбое."""
    try:
        headers = {
            "User-Agent": "PythonCourse/1.0",
            "Accept": "application/json",
        }
        with urlopen(Request(url, headers=headers), timeout=10) as response:
            return json.load(response)
    except HTTPError as error:
        if error.code == 404:
            raise ValueError("Объект не найден.") from error
        raise ValueError(f"Ошибка сервиса HTTP {error.code}.") from error
    except (URLError, TimeoutError, json.JSONDecodeError) as error:
        if retry:
            return get_json(url, retry=False)
        message = "Не удалось получить данные. Повторите позже."
        raise ValueError(message) from error


# Практика 4, задача 1 (слайд 39). Поиск покемона.
@dataclass
class Pokemon:
    """Хранить данные для карточки и тренировочного боя."""

    name: str
    types: list[str]
    weight: float
    height: float
    abilities: list[str]
    stats: dict[str, int]

    @classmethod
    def from_api(cls, data):
        """Перевести гектограммы в килограммы, а дециметры в метры.

        >>> info = {"name": "ditto", "weight": 40, "height": 3,
        ...         "types": [{"type": {"name": "normal"}}],
        ...         "abilities": [], "stats": []}
        >>> pokemon = Pokemon.from_api(info)
        >>> pokemon.weight, pokemon.height, pokemon.types
        (4.0, 0.3, ['normal'])
        """
        return cls(
            data["name"],
            [item["type"]["name"] for item in data["types"]],
            data["weight"] / 10,
            data["height"] / 10,
            [item["ability"]["name"] for item in data["abilities"]],
            {item["stat"]["name"]: item["base_stat"]
             for item in data["stats"]},
        )

    def show(self):
        """Напечатать полную карточку участника."""
        print("Имя:", self.name)
        print("Тип:", ", ".join(self.types))
        print("Вес:", self.weight, "кг")
        print("Рост:", self.height, "м")
        print("Способности:", ", ".join(self.abilities))
        for key, value in self.stats.items():
            print(key, value)


def read_name(prompt="Имя покемона: "):
    """Получить английское имя без пробелов по краям."""
    name = input(prompt).strip().lower()
    if not re.fullmatch(r"[a-z][a-z0-9-]*", name):
        raise ValueError("Введите имя латиницей, например clefairy.")
    return name


def load_pokemon(name):
    """Запросить карточку по имени из всего каталога."""
    return Pokemon.from_api(get_json(f"{POKE_API}/{name}/"))


def pokemon_search():
    """Показать первые 20 имён и запросить сведения по выбору."""
    data = get_json(f"{POKE_API}/?limit=20&offset=0")
    for number, item in enumerate(data["results"], start=1):
        print(number, item["name"])
    load_pokemon(read_name()).show()


# Лекция 4, задача 2 (слайд 22). Проект library и приложение catalog.
class CatalogConfig(AppConfig):
    """Зарегистрировать приложение в модуле с его представлениями."""

    name = __name__
    label = "catalog"
    verbose_name = "Каталог"


# Лекция 4, задача 3 (слайд 37). Карточка книги.
def book_detail(request):
    """Передать сведения о книге в шаблон book_detail.html."""
    book = {
        "title": "Капитанская дочка",
        "author": "Александр Пушкин",
        "year": 1836,
    }
    return render(request, "book_detail.html", {"book": book})


# Практика 4, задача 2 (слайд 40). Фотографии собак.
def get_breeds():
    """Вернуть пронумерованный список пород по алфавиту."""
    breeds = get_json(f"{DOG_API}/breeds/list/all")["message"]
    return list(enumerate(sorted(breeds), start=1))


def parse_breeds(text):
    """Убрать пустые элементы и повторы, сохранив порядок ввода.

    >>> parse_breeds("African, chow, , DINGO, chow")
    ['african', 'chow', 'dingo']
    """
    names = [name.strip().lower() for name in text.split(",")]
    return list(dict.fromkeys(name for name in names if name))


def get_photos(names, available):
    """Получить фотографии известных пород и список ошибок."""
    photos = []
    errors = []
    for name in names:
        if name not in available:
            errors.append(f"Нет такой породы — {name}.")
            continue
        try:
            data = get_json(f"{DOG_API}/breed/{name}/images/random")
            photos.append((name, data["message"]))
        except ValueError as error:
            errors.append(f"{name} — {error}")
    return photos, errors


def dogs(request):
    """Показать форму, фотографии и нумерованный список пород."""
    text = request.GET.get("breeds", "")
    context = {"text": text}
    try:
        breeds = get_breeds()
        context["breeds"] = breeds
        if "breeds" in request.GET:
            names = parse_breeds(text)
            if not names:
                raise ValueError("Введите хотя бы одну породу.")
            available = {name for number, name in breeds}
            photos, errors = get_photos(names, available)
            context.update(photos=photos, errors=errors)
    except ValueError as error:
        context["errors"] = [str(error)]
    return render(request, "dogs.html", context)


# Загрузчик locmem позволяет хранить именованные шаблоны в одном файле.
TEMPLATES = {
    "base.html": """
<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Каталог</title>
</head>
<body>
  <nav>
    <a href="{% url 'dogs' %}">Породы собак</a>
    <a href="{% url 'book' %}">Книга</a>
  </nav>
  <main>{% block content %}{% endblock %}</main>
</body>
</html>
""",
    "book_detail.html": """
{% extends "base.html" %}
{% block content %}
  <h1>{{ book.title }}</h1>
  <p>Автор — {{ book.author }}</p>
  <p>Год издания — {{ book.year }}</p>
{% endblock %}
""",
    "dogs.html": """
{% extends "base.html" %}
{% block content %}
  <h1>Фотографии собак</h1>
  <form method="get">
    <label for="breeds">Породы через запятую</label>
    <input id="breeds" name="breeds" value="{{ text }}"
           placeholder="african, chow, dingo" required>
    <button>Показать фотографии</button>
  </form>
  {% for error in errors %}<p>{{ error }}</p>{% endfor %}
  {% for name, url in photos %}
    <figure>
      <img src="{{ url }}" alt="{{ name }}" width="300">
      <figcaption>{{ name }}</figcaption>
    </figure>
  {% endfor %}
  <h2>Все породы</h2>
  <ol>
    {% for number, name in breeds %}
      <li value="{{ number }}">{{ name }}</li>
    {% endfor %}
  </ol>
{% endblock %}
""",
}

urlpatterns = [
    path("", dogs, name="dogs"),
    path("book/", book_detail, name="book"),
]


def configure_library():
    """Настроить локальный проект library без отдельного settings.py."""
    conf.settings.configure(
        SECRET_KEY=token_urlsafe(32),
        ALLOWED_HOSTS=["127.0.0.1", "localhost"],
        ROOT_URLCONF=__name__,
        INSTALLED_APPS=[f"{__name__}.CatalogConfig"],
        LANGUAGE_CODE="ru",
        TIME_ZONE="Asia/Yekaterinburg",
        STATIC_URL="/static/",
        TEMPLATES=[{
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "OPTIONS": {
                "loaders": [
                    ("django.template.loaders.locmem.Loader", TEMPLATES),
                ],
            },
        }],
    )
    django.setup()


# Практика 4, задача 3 (слайд 41). Менеджер команды.
def battle(first, second):
    """Вернуть победителя боя, сохранив исходное здоровье участников.

    Быстрый участник ходит первым. При равной скорости начинает первый
    выбранный участник. Удар снимает минимум одну единицу здоровья.

    >>> a = Pokemon("a", [], 1, 1, [], dict(hp=5, attack=6, defense=1,
    ...                                    speed=9))
    >>> b = Pokemon("b", [], 1, 1, [], dict(hp=5, attack=6, defense=1,
    ...                                    speed=2))
    >>> battle(b, a), a.stats["hp"]
    ('a', 5)
    >>> battle(a, a)
    Traceback (most recent call last):
    ...
    ValueError: Выберите двух разных участников.
    """
    if first.name == second.name:
        raise ValueError("Выберите двух разных участников.")
    if second.stats["speed"] > first.stats["speed"]:
        first, second = second, first
    health = {p.name: p.stats["hp"] for p in (first, second)}
    while True:
        damage = max(1, first.stats["attack"] - second.stats["defense"])
        health[second.name] -= damage
        if health[second.name] <= 0:
            return first.name
        first, second = second, first


def find_member(team, name):
    """Найти участника команды по имени."""
    if name not in team:
        raise ValueError("В команде нет такого покемона.")
    return team[name]


def manage_team():
    """Управлять составом команды до выхода из меню."""
    team = {}
    while True:
        print("Команда:", ", ".join(team) or "пока пуста")
        print("1 — добавить, 2 — удалить, 3 — показать всех")
        print("4 — найти, 5 — бой, 0 — выход")
        action = input("Действие: ").strip()
        try:
            if action == "0":
                return
            if action == "1":
                name = read_name()
                if name in team:
                    print("Этот покемон уже в команде.")
                    continue
                pokemon = load_pokemon(name)
                team[pokemon.name] = pokemon
            elif action == "2":
                member = find_member(team, read_name())
                del team[member.name]
            elif action == "3":
                for member in team.values():
                    member.show()
            elif action == "4":
                find_member(team, read_name()).show()
            elif action == "5":
                if len(team) < 2:
                    print("Сначала добавьте двух участников.")
                    continue
                first = find_member(team, read_name("Первый: "))
                second = find_member(team, read_name("Второй: "))
                print("Победитель:", battle(first, second))
            else:
                print("Введите число от 0 до 5.")
        except ValueError as error:
            print(error)


def main():
    """Запустить выбранную задачу четвёртой практики."""
    print("1 — поиск покемона, 2 — сайт Django, 3 — команда")
    choice = input("Номер задачи: ").strip()
    if choice == "1":
        try:
            pokemon_search()
        except ValueError as error:
            print(error)
    elif choice == "2":
        configure_library()
        print("Откройте http://127.0.0.1:8010/")
        call_command("runserver", "127.0.0.1:8010", use_reloader=False)
    elif choice == "3":
        manage_team()
    else:
        print("Выберите 1, 2 или 3.")


if __name__ == "__main__":
    main()

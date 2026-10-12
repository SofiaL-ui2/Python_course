# -*- coding: utf-8 -*-
"""Лекция 3. Объектно-ориентированное программирование в Python.

Запуск примеров из папки с файлом
    python practice_3_object_oriented_programming_in_python.py

Проверка примеров из документации
    python -m doctest -v practice_3_object_oriented_programming_in_python.py

Задачи 1–4 развивают один класс книги. У практик своя нумерация.
Денежные суммы в примерах заданы в рублях.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date
from decimal import ROUND_HALF_UP, Decimal


# Лекция 3, задача 4. Интерфейс для печати сведений.
class Printable(ABC):
    """Задать общий способ печати для разных объектов."""

    @abstractmethod
    def print_info(self):
        """Вывести сведения об объекте."""


# Лекция 3, задачи 1, 3 и 4. Книга и её свойства.
class Book(Printable):
    """Хранить название, автора и год издания.

    >>> book = Book.from_string("Дубровский|А. Пушкин|1841")
    >>> book.print_info()
    Дубровский — А. Пушкин (1841)
    >>> book == Book("Дубровский", "А. Пушкин", 1841)
    True
    >>> book.age == date.today().year - 1841
    True
    """

    def __init__(self, title, author, year):
        """Создать книгу по трём полям издания."""
        self.title = title
        self.author = author
        self.year = year

    def info(self):
        """Вернуть краткое описание книги."""
        return f"{self.title} — {self.author} ({self.year})"

    def __str__(self):
        """Показать описание книги при вызове str."""
        return self.info()

    def __eq__(self, other):
        """Сравнить тип издания и все его поля, включая формат."""
        if type(self) is not type(other):
            return NotImplemented
        return vars(self) == vars(other)

    @property
    def age(self):
        """Вычислить возраст по году издания на момент обращения."""
        return date.today().year - self.year

    @classmethod
    def from_string(cls, line):
        """Разобрать строку вида «название|автор|год»."""
        title, author, year = (part.strip() for part in line.split("|"))
        return cls(title, author, int(year))

    def print_info(self):
        """Вывести описание в терминал."""
        print(self.info())


# Лекция 3, задача 2. Наследование.
class Ebook(Book):
    """Добавить к книге формат электронного файла.

    >>> Ebook("Дубровский", "А. Пушкин", 1841, "PDF").info()
    'Дубровский — А. Пушкин (1841), PDF'
    """

    def __init__(self, title, author, year, file_format="EPUB"):
        """Сохранить общие поля книги и формат файла."""
        super().__init__(title, author, year)
        self.format = file_format

    def info(self):
        """Дополнить описание форматом."""
        return f"{super().info()}, {self.format}"


# Практика 3, задача 1 (слайд 33). Сотрудники.
@dataclass
class Employee:
    """Сотрудник получает фиксированный оклад.

    >>> Employee("Саша", 40000).calculate_salary()
    40000
    >>> Manager("Вера", 50000, 7000).calculate_salary()
    57000
    >>> Developer("Антон", 60000, 3, 800).calculate_salary()
    62400
    """

    name: str
    salary: int

    def calculate_salary(self):
        """Вернуть оклад за месяц."""
        return self.salary


@dataclass
class Manager(Employee):
    """Менеджер получает премию за выполнение плана."""

    bonus: int

    def calculate_salary(self):
        """Прибавить премию к окладу."""
        return super().calculate_salary() + self.bonus


@dataclass
class Developer(Employee):
    """Разработчику оплачивают сверхурочные часы."""

    overtime_hours: int
    hourly_rate: int

    def calculate_salary(self):
        """Прибавить оплату за переработку."""
        extra_pay = self.overtime_hours * self.hourly_rate
        return super().calculate_salary() + extra_pay


# Практика 3, задача 2 (слайд 34). Транспорт.
@dataclass
class Vehicle:
    """Транспортное средство с названием модели."""

    model: str

    def describe(self):
        """Вернуть название модели."""
        return self.model


class Car(Vehicle):
    """Легковой автомобиль."""

    def describe(self):
        """Описать назначение автомобиля."""
        return f"Автомобиль {self.model} перевозит пассажиров по дорогам."


class Boat(Vehicle):
    """Лодка с мотором."""

    def describe(self):
        """Описать маршрут лодки."""
        return f"Лодка {self.model} ходит по реке."


class Plane(Vehicle):
    """Пассажирский самолёт."""

    def describe(self):
        """Описать назначение самолёта."""
        return f"Самолёт {self.model} летает между городами."


# Практика 3, задача 3 (слайд 35). Онлайн-магазин.
@dataclass(eq=False)
class Product:
    """Карточка товара с ценой за единицу и остатком на складе."""

    name: str
    category: str
    price: Decimal
    stock: int

    def __post_init__(self):
        """Проверить цену и остаток перед продажей."""
        if self.price < 0 or self.stock < 0:
            raise ValueError("Цена и остаток не могут быть отрицательными.")


@dataclass
class Customer:
    """Хранить данные покупателя и его оплаченные заказы."""

    name: str
    email: str
    orders: list = field(default_factory=list)


class ShoppingCart:
    """Управлять количеством товаров до оформления заказа.

    >>> tea = Product("Чай", "Напитки", Decimal("100"), 5)
    >>> cart = ShoppingCart()
    >>> cart.add(tea)
    >>> cart.add(tea, 2)
    >>> cart.update(tea, 2)
    >>> buyer = Customer("Аня", "anna@example.org")
    >>> order = Order.checkout(buyer, cart, discount=10, tax=20)
    >>> order.total
    Decimal('216.00')
    >>> tea.stock, len(buyer.orders), cart.items
    (3, 1, {})
    >>> cart.add(tea, 4)
    Traceback (most recent call last):
    ...
    ValueError: Проверьте количество и остаток товара.
    """

    def __init__(self):
        """Создать отдельную корзину для покупателя."""
        self.items = {}

    def add(self, product, quantity=1):
        """Увеличить количество выбранного товара."""
        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Укажите положительное целое количество.")
        self.update(product, self.items.get(product, 0) + quantity)

    def update(self, product, quantity):
        """Установить новое количество в пределах остатка."""
        if not isinstance(quantity, int) or not 0 < quantity <= product.stock:
            raise ValueError("Проверьте количество и остаток товара.")
        self.items[product] = quantity

    def remove(self, product):
        """Убрать всю позицию из корзины."""
        self.items.pop(product, None)


@dataclass(frozen=True)
class Order:
    """Сохранить состав заказа и итог на момент покупки."""

    items: tuple
    total: Decimal

    @classmethod
    def checkout(cls, customer, cart, discount=0, tax=0):
        """Оформить покупку и записать её в историю клиента.

        Скидка и налог заданы в процентах. Налог начисляется на сумму
        после скидки. До списания проверяется весь заказ, поскольку
        остатки на складе могли измениться.
        """
        if not cart.items or not 0 <= discount <= 100 or tax < 0:
            raise ValueError("Проверьте корзину, скидку и налог.")
        lines = []
        subtotal = Decimal("0")
        for product, count in cart.items.items():
            if count > product.stock:
                raise ValueError(f"Недостаточно товара «{product.name}».")
            lines.append((product.name, count, product.price))
            subtotal += product.price * count

        amount = subtotal * (100 - discount) * (100 + tax) / 10000
        total = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        order = cls(tuple(lines), total)
        for product, count in cart.items.items():
            product.stock -= count
        customer.orders.append(order)
        cart.items.clear()
        return order


# Практика 3, задача 4 (слайд 36). Космический корабль.
@dataclass
class CrewMember:
    """Член экипажа с ролью, навыками и запасом здоровья."""

    name: str
    role: str
    skills: set[str]
    health: int = 100

    def can(self, skill):
        """Проверить, может ли участник выполнить работу."""
        return self.health > 0 and skill in self.skills


@dataclass
class SpaceShip:
    """Корабль расходует одну единицу топлива на единицу пути."""

    fuel: int
    hull: int = 100
    speed: int = 0

    def fly(self, distance, pilot):
        """Пролететь один такт с заданной скоростью."""
        if not self.hull or not pilot.can("пилотирование"):
            raise ValueError("Нужны исправный корабль и пилот.")
        if not 0 < distance <= self.fuel:
            raise ValueError("Проверьте расстояние и запас топлива.")
        self.speed = distance
        self.fuel -= distance


@dataclass
class Mission:
    """Провести корабль к цели и пережить события полёта.

    >>> ship = SpaceShip(20)
    >>> pilot = CrewMember("Юля", "пилот", {"пилотирование"})
    >>> mission = Mission("Луна", 10, 1)
    >>> mission.step(ship, pilot, 6, "астероид")
    False
    >>> ship.hull, ship.fuel, mission.remaining
    (75, 14, 4)
    >>> mission.step(ship, pilot, 4)
    True
    """

    goal: str
    remaining: int
    repair_kits: int
    events = ("астероид", "авария", "штиль")

    def step(self, ship, pilot, speed, event="штиль"):
        """Обработать событие и сообщить, достигнута ли цель."""
        if event not in self.events:
            raise ValueError("Неизвестное событие.")
        ship.fly(min(speed, self.remaining), pilot)
        self.remaining -= ship.speed
        if event == "астероид":
            ship.hull = max(0, ship.hull - 25)
        elif event == "авария":
            pilot.health = max(0, pilot.health - 20)
        if not ship.hull or not self.remaining or not pilot.health:
            ship.speed = 0
        return self.remaining == 0 and ship.hull > 0

    def repair(self, ship, engineer):
        """Использовать один ремонтный комплект для восстановления корпуса."""
        if not engineer.can("ремонт") or not self.repair_kits:
            raise ValueError("Нужны инженер и ремонтный комплект.")
        if 0 < ship.hull < 100:
            ship.hull = min(100, ship.hull + 25)
            self.repair_kits -= 1


def main():
    """Показать решения в порядке слайдов лекции."""
    book = Book.from_string("Капитанская дочка|А. Пушкин|1836")
    book.print_info()
    print("Возраст книги в годах", book.age)
    Ebook(book.title, book.author, book.year, "PDF").print_info()

    print("1. Зарплаты")
    staff = [
        Employee("Лена", 40000),
        Manager("Вера", 50000, 7000),
        Developer("Антон", 60000, 3, 800),
    ]
    for employee in staff:
        print(employee.name, employee.calculate_salary(), "руб.")

    print("2. Транспорт")
    for vehicle in (Car("Лада"), Boat("Волга"), Plane("Ту-204")):
        print(vehicle.describe())

    print("3. Магазин")
    customer = Customer("Аня", "anna@example.org")
    cart = ShoppingCart()
    pen = Product("Ручка", "Канцтовары", Decimal("30"), 8)
    paper = Product("Бумага", "Канцтовары", Decimal("150"), 2)
    cart.add(pen)
    cart.add(paper)
    cart.update(pen, 3)
    cart.remove(paper)
    order = Order.checkout(customer, cart, discount=10, tax=20)
    print(customer.name, order.items, order.total, "руб.")

    print("4. Полёт")
    ship = SpaceShip(50)
    pilot = CrewMember("Ира", "пилот", {"пилотирование"})
    engineer = CrewMember("Иван", "инженер", {"ремонт"})
    mission = Mission("Луна", 30, 2)
    mission.step(ship, pilot, 10, "астероид")
    print("Корпус после столкновения", ship.hull)
    mission.repair(ship, engineer)
    arrived = mission.step(ship, pilot, 20, "авария")
    print(mission.goal, "Цель достигнута" if arrived else "В пути")
    print("Топливо", ship.fuel, "Здоровье пилота", pilot.health)


if __name__ == "__main__":
    main()

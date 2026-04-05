import random

from application.tail_for_render import ELIXIR_TILE_CODE
from .item import Item


class Elixir(Item):
    """Базовый класс эликсиров — временное повышение характеристик.

    Attributes:
        subtype (str): DEXTERITY, STRENGTH, MAX_HEALTH
        value (int): величина повышения
        time (int): длительность в ходах
        name (str): название эликсира
    """

    def __init__(self, x, y):
        """Инициализирует эликсир."""

        super().__init__(x, y)
        self.kind = ELIXIR_TILE_CODE
        self.subtype = None
        self.value = 0
        self.time = 0
        self.name = "Неизвестный"


class Rapid(Elixir):
    """Стремительный настой — +5 DEX на 20 ходов."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "DEXTERITY"
        self.name = "Стремительный настой"
        self.value = 5
        self.time = 20


class Rat(Elixir):
    """Крысиная эссенция — +10 DEX на 10 ходов."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "DEXTERITY"
        self.name = "Крысиная эссенция"
        self.value = 10
        self.time = 10


class Spider(Elixir):
    """Паучий эликсир — случайный +DEX (5-15) на 8-12 ходов."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "DEXTERITY"
        self.name = "Паучий эликсир"
        self.value = random.randint(5, 15)
        self.time = random.randint(8, 12)


class Berserk(Elixir):
    """Берсерк-отвар — +5 STR на 20 ходов."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "STRENGTH"
        self.name = "Берсерк-отвар"
        self.value = 5
        self.time = 20


class Fire(Elixir):
    """Огненный эликсир — +10 STR на 10 ходов."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "STRENGTH"
        self.name = "Огненный эликсир"
        self.value = 10
        self.time = 10


class Troll(Elixir):
    """Троллий бульон — случайный +STR (5-15) на 8-12 ходов."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "STRENGTH"
        self.name = "Троллий бульон"
        self.value = random.randint(5, 15)
        self.time = random.randint(8, 12)


class Live(Elixir):
    """Живой эликсир — +20 MAX_HP на 20 ходов."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "MAX_HEALTH"
        self.name = "Живой эликсир"
        self.value = 20
        self.time = 20


class Blood(Elixir):
    """Кровавый регенератор — +50 MAX_HP на 10 ходов."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "MAX_HEALTH"
        self.name = "Кровавый регенератор"
        self.value = 50
        self.time = 10


class Bone(Elixir):
    """Костный нектар — случайный +MAX_HP (15-30) на 8-12 ходов."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "MAX_HEALTH"
        self.name = "Костный нектар"
        self.value = random.randint(15, 30)
        self.time = random.randint(8, 12)

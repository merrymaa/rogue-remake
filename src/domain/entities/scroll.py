import random

from application.tail_for_render import SCROLL_TILE_CODE
from .item import Item


class Scroll(Item):
    """Базовый класс свитков — повышение характеристик.

    Attributes:
        subtype (str): DEXTERITY, STRENGTH, MAX_HEALTH
        value (int): величина повышения
    """

    def __init__(self, x, y):
        """Инициализирует свиток."""

        super().__init__(x, y)
        self.kind = SCROLL_TILE_CODE
        self.subtype = None


class Wind(Scroll):
    """Свиток ветра — +10 DEX."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "DEXTERITY"
        self.name = "Свиток ветра"
        self.value = 10


class Acrobat(Scroll):
    """Пергамент акробата — +20 DEX."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "DEXTERITY"
        self.name = "Пергамент акробата"
        self.value = 20


class Shadow(Scroll):
    """Заклинание теней — случайный +DEX (5-30)."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "DEXTERITY"
        self.name = "Заклинание теней"
        self.value = random.randint(5, 30)


class Power(Scroll):
    """Свиток мощи — +10 STR."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "STRENGTH"
        self.name = "Свиток мощи"
        self.value = 10


class Cursed(Scroll):
    """Проклятый манускрипт — +20 STR."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "STRENGTH"
        self.name = "Проклятый манускрипт"
        self.value = 20


class Formula(Scroll):
    """Формула берсерка — случайный +STR (5-30)."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "STRENGTH"
        self.name = "Формула берсерка"
        self.value = random.randint(5, 30)


class Heal(Scroll):
    """Свиток исцеления — +20 MAX_HP."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "MAX_HEALTH"
        self.name = "Свиток исцеления"
        self.value = 20


class Runic(Scroll):
    """Рунический свиток жизни — +50 MAX_HP."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "MAX_HEALTH"
        self.name = "Рунический свиток жизни"
        self.value = 50


class Vitality(Scroll):
    """Пергамент витальности — случайный +MAX_HP (1-100)."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.subtype = "MAX_HEALTH"
        self.name = "Пергамент витальности"
        self.value = random.randint(1, 100)

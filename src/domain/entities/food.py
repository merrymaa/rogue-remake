import random

from application.tail_for_render import FOOD_TILE_CODE
from .item import Item


class Food(Item):
    """Базовый класс еды — восстановление HP.

    Attributes:
        value (int): количество восстанавливаемых HP
    """

    def __init__(self, x, y):
        """Инициализирует еду."""

        super().__init__(x, y)
        self.kind = FOOD_TILE_CODE


class Ration(Food):
    """Скудный паек выжившего — +10 HP."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Скудный паек выжившего"
        self.value = 10


class Bread(Food):
    """Тухлая лепёшка — +25 HP."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Тухлая лепёшка"
        self.value = 25


class Jelly(Food):
    """Кровавый студень — +50 HP."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Кровавый студень"
        self.value = 50


class Porridge(Food):
    """Подвальная каша — +100 HP."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Подвальная каша"
        self.value = 100


class Fruit(Food):
    """Хаотический фрукт — случайное +HP (5-250)."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Хаотический фрукт"
        self.value = random.randint(5, 125)

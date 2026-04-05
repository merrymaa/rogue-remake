from application.tail_for_render import TREASURE_TILE_CODE, KEY_TILE_CODE
from .gameobject import GameObject


class Item(GameObject):
    """Базовый класс для всех предметов.

    Можно собирать в рюкзак.

    Attributes:
        value (int): значение увеличения характеристики.
    """

    def __init__(self, x: int, y: int):
        """Инициализация предмета.

        Args:
            x (int): координата Х.
            y (int): координата Y.
        """
        super().__init__(x, y)
        self.value = 0

    def create(self):
        """Активирует предмет для отображения на карте."""
        self.active = True


class Treasure(Item):
    """Описание сокровищ."""

    def __init__(self, x, y):
        """Инициализирует сокровище со случайной стоимостью."""
        super().__init__(x, y)
        self.kind = TREASURE_TILE_CODE
        self.name = "Сокровище"
        self.cost = 0

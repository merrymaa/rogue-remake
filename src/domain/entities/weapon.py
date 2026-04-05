import random

from application.tail_for_render import WEAPON_TILE_CODE
from .item import Item


class Weapon(Item):
    """Оружие ближнего/дальнего боя.

    Носит игрок, увеличивает урон.

    Attributes:
        strength (int): урон оружия
    """

    def __init__(self, x, y):
        """Инициализирует оружие."""

        super().__init__(x, y)
        self.strength = 0
        self.kind = WEAPON_TILE_CODE


class Tick(Weapon):
    """Клещ тролля — +5 урона."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Клещ тролля"
        self.strength = 5


class Fang(Weapon):
    """Клык берсерка — +10 урона."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Клык берсерка"
        self.strength = 10


class Fist(Weapon):
    """Железный кулак — случайный урон +5-20."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Железный кулак"
        self.strength = random.randint(5, 20)


class Hummer(Weapon):
    """Молот великана — +7 урона."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Молот великана"
        self.strength = 7


class Axe(Weapon):
    """Топор ярости — +12 урона."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Топор ярости"
        self.strength = 12


class Mace(Weapon):
    """Булава грома — случайный урон +5-20."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Булава грома"
        self.strength = random.randint(5, 20)


class Crossbow(Weapon):
    """Арбалет силы — +3 урона."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Арбалет силы"
        self.strength = 3


class Onion(Weapon):
    """Лук мамонта — +8 урона."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Лук мамонта"
        self.strength = 8


class Spear(Weapon):
    """Копьё титана — случайный урон +5-20."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = "Копьё титана"
        self.strength = random.randint(5, 20)

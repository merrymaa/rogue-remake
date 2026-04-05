import random
from random import choice

from application.tail_for_render import (
    ZOMBIE_TILE_CODE,
    VAMPIRE_TILE_CODE,
    GHOST_TILE_CODE,
    OGRE_TILE_CODE,
    SNAKE_TILE_CODE,
    MIMIC_TILE_CODE,
)
from .gameobject import Creature
from .monsters_names import MONSTERS_NAMES


class Enemy(Creature):
    """Базовый класс монстров.

    Наследуется от Creature. Имеет имя, уровень враждебности и паттерн перемещения.

    Attributes:
        hostility (int): уровень враждебности (None до инициализации).
        behaviour: паттерн перемещения монстра (None до инициализации).
        steps (tuple[int, int]): возможные направления движения.
        next_step (tuple[int, int]): следующий шаг для перемещения.
        first_contact (bool): первый контакт с игроком (False до атаки).
    """

    STEPS = [(0, -1), (0, 1), (-1, 0), (1, 0)]

    def __init__(self, x, y):
        """Инициализация врага на позиции (x, y).

        Args:
            x (int): координата X на карте.
            y (int): координата Y на карте.
        """

        super().__init__(x, y)
        self.hostility = None
        self.behaviour = False
        self.steps = self.STEPS
        self.next_step = random.choice(self.steps)
        self.first_contact = False

    def create(self):
        """Присваивает имя монстру, активирует."""

        self.give_name()
        self.active = True

    def give_name(self):
        """Присваивает уникальное имя из MONSTERS_NAMES."""

        random_name = choice(MONSTERS_NAMES)
        self.name = f"{self.__class__.__name__} {random_name}"

    def __repr__(self):
        """Строковое представление для отладки."""

        return f"{self.kind} {self.name}"

    def change_vector(self, rooms=None) -> None:
        """Смена направления движения."""
        pass

    def get_vector(self, rooms=None) -> tuple[int, int]:
        """Получение вектора направления движения."""
        pass

    def invisible(self):
        """Включение режима невидимости."""

        if random.random() < 0.125:
            self.active = False
        else:
            self.active = True


class Zombie(Enemy):
    """Зомби - медленный, живучий монстр со средними силой атаки и враждебности."""

    BASIC_HEALTH = 100
    BASIC_STRENGTH = 50
    BASIC_DEXTERITY = 25
    BASIC_HOSTILITY = 4

    def __init__(self, x, y):
        """Инициализирует зомби на позиции (x, y)."""

        super().__init__(x, y)
        self.kind = ZOMBIE_TILE_CODE
        self.health = self.BASIC_HEALTH
        self.dexterity = self.BASIC_DEXTERITY
        self.strength = self.BASIC_STRENGTH
        self.hostility = self.BASIC_HOSTILITY

    def change_vector(self, rooms=None):
        self.next_step = random.choice(self.steps)

    def get_vector(self, rooms=None):
        return self.next_step


class Vampire(Enemy):
    """Вампир - быстрый, живучий и сильный враг высасывающий здоровье.

    Отнимает некоторое количество максимального уровня здоровья игроку при успешной атаке. Первый удар по вампиру - всегда промах.
    """

    BASIC_HEALTH = 100
    BASIC_STRENGTH = 50
    BASIC_DEXTERITY = 75
    BASIC_HOSTILITY = 6

    def __init__(self, x, y):
        """Инициализирует вампира на позиции (x, y)."""

        super().__init__(x, y)
        self.kind = VAMPIRE_TILE_CODE
        self.health = self.BASIC_HEALTH
        self.dexterity = self.BASIC_DEXTERITY
        self.strength = self.BASIC_STRENGTH
        self.hostility = self.BASIC_HOSTILITY
        self.first_knock = False

    def get_vector(self, rooms=None):
        return random.choice(self.steps)


class Ghost(Enemy):
    """Приведение - быстрый, но слабый и лояльный монстр.

    Постоянно телепортируется по комнате и периодически становится невидимым, пока игрок не вступил в бой.
    """

    BASIC_HEALTH = 50
    BASIC_STRENGTH = 25
    BASIC_DEXTERITY = 75
    BASIC_HOSTILITY = 2

    def __init__(self, x, y):
        """Инициализирует приведение на позиции (x, y)."""

        super().__init__(x, y)
        self.kind = GHOST_TILE_CODE
        self.health = self.BASIC_HEALTH
        self.dexterity = self.BASIC_DEXTERITY
        self.strength = self.BASIC_STRENGTH
        self.hostility = self.BASIC_HOSTILITY
        self.x_room_min, self.y_room_min, self.x_room_max, self.y_room_max = (
            None,
            None,
            None,
            None,
        )

    def get_vector(self, rooms=None):
        self.invisible()

        if self.x_room_min:
            new_x = random.randint(self.x_room_min, self.x_room_max)
            new_y = random.randint(self.y_room_min, self.y_room_max)
        else:

            for list_rooms in rooms:
                for room in list_rooms:
                    if room.x1 < self.x < room.x2 and room.y1 < self.y < room.y2:
                        self.x_room_min = room.x1
                        self.y_room_min = room.y1
                        self.x_room_max = room.x2
                        self.y_room_max = room.y2

            new_x = random.randint(self.x_room_min, self.x_room_max)
            new_y = random.randint(self.y_room_min, self.y_room_max)

        return new_x - self.x, new_y - self.y

    def change_vector(self, rooms=None):
        return self.get_vector(rooms)


class Ogre(Enemy):
    """Огр - мощный монстр с сильной атакой.

    Ходит по комнате на две клетки. После каждой атаки отдыхает один ход, затем гарантированно контактирует.
    """

    BASIC_HEALTH = 120
    BASIC_STRENGTH = 90
    BASIC_DEXTERITY = 25
    BASIC_HOSTILITY = 4
    STEPS = [(0, -2), (0, 2), (-2, 0), (2, 0)]

    def __init__(self, x, y):
        """Инициализирует огра на позиции (x, y)."""

        super().__init__(x, y)
        self.kind = OGRE_TILE_CODE
        self.steps = self.STEPS
        self.health = self.BASIC_HEALTH
        self.dexterity = self.BASIC_DEXTERITY
        self.strength = self.BASIC_STRENGTH
        self.hostility = self.BASIC_HOSTILITY
        self.rest_after_strike = False

    def get_vector(self, rooms=None):
        return random.choice(self.steps)


class Snake(Enemy):
    """Змей-маг - очень быстрый и опасный монстр.

    Ходит по карте по диагонали, постоянно меняя сторону. У каждой успешной атаки есть вероятность "усыпить" героя на один ход.
    """

    BASIC_HEALTH = 100
    BASIC_STRENGTH = 25
    BASIC_DEXTERITY = 100
    BASIC_HOSTILITY = 6
    STEPS = [(1, 1), (-1, 1), (-1, -1), (1, -1)]

    def __init__(self, x, y):
        """Инициализирует змея-мага на позиции (x, y)."""

        super().__init__(x, y)
        self.kind = SNAKE_TILE_CODE
        self.steps = self.STEPS
        self.health = self.BASIC_HEALTH
        self.dexterity = self.BASIC_DEXTERITY
        self.strength = self.BASIC_STRENGTH
        self.hostility = self.BASIC_HOSTILITY

    def get_vector(self, rooms=None):
        return random.choice(self.steps)

    @staticmethod
    def do_paralise() -> bool:
        """Шанс паралича игрока (11/12 = 91.7%)."""

        result = False
        paralize = random.randint(0, 11)
        if paralize < 2:
            result = True
        return result


class Mimic(Enemy):
    """Мимик - быстрый, живучий, но лояльный монстр.

    Имитирует предметы. Не двигается.
    """

    BASIC_HEALTH = 75
    BASIC_STRENGTH = 25
    BASIC_DEXTERITY = 75
    BASIC_HOSTILITY = 2
    STEPS = [(0, 0)]

    DISGUISES = ["food", "weapon", "elixir", "scroll"]

    def __init__(self, x, y):
        """Инициализирует мимика на позиции (x, y)."""

        super().__init__(x, y)
        self.kind_true = MIMIC_TILE_CODE
        self.kind = choice(self.DISGUISES)
        self.masked = True
        self.steps = self.STEPS
        self.health = self.BASIC_HEALTH
        self.dexterity = self.BASIC_DEXTERITY
        self.strength = self.BASIC_STRENGTH
        self.hostility = self.BASIC_HOSTILITY

    def get_vector(self, rooms=None):
        return 0, 0

class GameObject:
    """Базовый класс всех игровых объектов.

    Используется для единообразного представления всех сущностей: монстры, герой, предметы. Передается в presentation слой через WorldView.

    Attributes:
        x (int): координата X на карте (0..PLAYS_FIELD_WIDTH).
        y (int): координата Y на карте (0..PLAYS_FIELD_HEIGHT).
        kind (str): код вида *_TILE_CODE из tile_for_render для отрисовки.
        active (bool): активен ли объект, отображать или нет.
    """

    def __init__(self, x, y):
        """Инициализирует объект на позиции (x, y).

        Args:
            x (int): начальная координата Х.
            y (int): начальная координата Y.
        """
        self.x = x
        self.y = y
        self.kind = None
        self.active = False

    def set_kind(self, kind):
        """Устанавливает код вида для слоя presentation.

        Args:
            kind (str): код из tile_for_render (*_TILE_CODE).
        """
        self.kind = kind


class Creature(GameObject):
    """Описание характеристик живого существа.

    Наследники: Enemy, Player. Имеет здоровье, характеристики, может двигаться и сражаться.

    Attributes:
        name (str | None): имя существа.
        health (int | None): текущее здоровье.
        dexterity (int | None): ловкость (влияет на промахи).
        strength (int | None): сила (влияет на урон).
    """

    def __init__(self, x, y):
        """Инициализирует существо на позиции (x, y).

        Args:
            x (int): начальная координата X (0..PLAYS_FIELD_WIDTH).
            y (int): начальная координата Y (0..PLAYS_FIELD_HEIGHT).
        """
        super().__init__(x, y)
        self.name = None
        self.health = None
        self.dexterity = None
        self.strength = None

    def move(self, dx: int, dy: int):
        """Перемещает существо относительно текущей позиции.

        Args:
            dx (int): сдвиг по X (-1, 0, 1).
            dy (int): сдвиг по Y (-1, 0, 1).
        """
        self.x += dx
        self.y += dy

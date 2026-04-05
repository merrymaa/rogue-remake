from dataclasses import dataclass


@dataclass
class TileView:
    """Представление клетки игрового поля для слоя presentation.

    Используется для передачи информации о типе клетки (пол, стена, дверь) между слоями domain и presentation.

    Attributes:
        kind (str): код клетки игрового поля из tile_for_render (*_TILE_CODE).
        visible (bool): видимость клетки.
        explored (bool): была ли клетка ранее исследована.
    """

    kind: str
    visible: bool
    explored: bool


@dataclass
class EntityView:
    """Представление игровой сущности с координатами.

    Передает позицию и тип сущности (герой, монстр, предмет) для отрисовки в слое presentation.

    Attributes:
        x (int): координата X на карте (0..PLAYS_FIELD_WIDTH).
        y (int): координата Y на карте (0..PLAYS_FIELD_HEIGHT).
        kind (str): код клетки игрового поля из tile_for_render (*_TILE_CODE).
    """

    x: int
    y: int
    kind: str


@dataclass
class BackpackSlotView:
    """Слот рюкзака для отображения в HUD.

    Attributes:
        type (str): тип предмета в слоте.
        count (int): количество предметов в слоте.
        items_preview (str): краткое описание содержимого для отображения.
    """

    type: str
    count: int
    items_preview: str = ""


@dataclass
class HUDView:
    """Представление информации о состоянии игрока.

    Передает характеристики героя для отображения в слое presentation.

    Attributes:
        hp (int): текущее здоровье (0..max_health).
        hp_max (int): максимальное здоровье.
        dexterity (int): ловкость (влияет на уклонение от ударов).
        strength (int): сила (влияет на урон).
        level (int): номер текущего уровня подземелья.
        treasure (int): количество собранных сокровищ.
        weapon (str): название текущего оружия.
        backpack_slots (list[BackpackSlotView]): слоты рюкзака.
        buffs (str): активные баффы.
    """

    hp: int
    hp_max: int
    dexterity: int
    strength: int
    level: int
    treasure: int
    weapon: str
    backpack_slots: list[BackpackSlotView] = None
    buffs: str = ""


@dataclass
class WorldView:
    """Полное игровое состояние для отрисовки одним кадром.

    Передает данные между слоями domain и presentation. Содержит карту, сущности, панель информации и сообщения.

    Attributes:
        tiles: (list[list[TileView]]): двумерный массив клеток игрового поля (PLAYS_FIELD_WIDTH х PLAYS_FIELD_HEIGHT).
        entities: (list[EntityView]): список всех сущностей (герой, монстры, предметы).
        hud: (HUDView): панель состояния игрока.
        message: (str): системное сообщение (максимальная ширина экрана).
        menu_lines (list[str]): строки меню.
    """

    tiles: list[list[TileView]]
    entities: list[EntityView]
    hud: HUDView
    message: str
    menu_lines: list[str]

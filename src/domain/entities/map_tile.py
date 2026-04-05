from dataclasses import dataclass


@dataclass
class Tile:
    """Базовая клетка подземелья.

    Используется в Dungeon для определения проходимости и видимости.

    Attributes:
        walkable (bool): определяет проходимость сквозь клетку
        transparent (bool): определяет видимость сквозь клетку
        kind (str): тип клетки
        visible (bool): видна ли игроку сейчас
        explored (bool): была ли когда-то видна
    """

    walkable: bool
    transparent: bool
    kind: str

    visible: bool = False
    explored: bool = False


@dataclass
class Map:
    """Игровая карта уровня.

    Attributes:
        tiles (list[list[Tile]]): двумерный массив клеток
    """

    tiles: list[list["Tile"]]

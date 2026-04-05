"""Рендеринг подземелий roguelike.

Генерирует MapTile[width][height] из Dungeon для Level._convert_to_domain_map().
"""

from dataclasses import dataclass

from application.tail_for_render import (
    EMPTY_TILE_CODE,
    HORIZONTAL_WALL_TILE_CODE,
    VERTICAL_WALL_TILE_CODE,
    LEFT_TOP_CORNER_TILE_CODE,
    LEFT_BOTTOM_CORNER_TILE_CODE,
    RIGHT_TOP_CORNER_TILE_CODE,
    RIGHT_BOTTOM_CORNER_TILE_CODE,
    FLOOR_TILE_CODE,
    DOOR_TILE_CODE,
    CORRIDOR_TILE_CODE,
    STAIRS_TILE_CODE,
)
from .dungeon import Dungeon
from ..entities.room import Room


@dataclass
class MapTile:
    """Промежуточная модель клеток для передачи в Level.

    Attributes:
        kind (str): TILE_CODE из tail_for_render
    """

    kind: str


def draw_black_map(width, height):
    """Создает пустую черную карту.

    Args:
        width (int): ширина карты
        height (int): высота карты

    Returns:
        list[list[str]]: карта с EMPTY_TILE_CODE
    """

    return [[EMPTY_TILE_CODE for _ in range(width)] for _ in range(height)]


def draw_borders(
    tiles,
    x1,
    y1,
    x2,
    y2,
):
    """Рисует рамку комнаты (углы + стены).

    Args:
        tiles: карта для модификации
        x1 (int): координата X левого верхнего угла
        y1 (int): координата Y левого верхнего угла
        x2 (int): координата X правого нижнего угла
        y2 (int): координата Y правого нижнего угла
    """

    for x in range(x1 + 1, x2 - 1):
        tiles[y1][x] = HORIZONTAL_WALL_TILE_CODE
        tiles[y2 - 1][x] = HORIZONTAL_WALL_TILE_CODE

    for y in range(y1 + 1, y2 - 1):
        tiles[y][x1] = VERTICAL_WALL_TILE_CODE
        tiles[y][x2 - 1] = VERTICAL_WALL_TILE_CODE

        tiles[y1][x1] = LEFT_TOP_CORNER_TILE_CODE
        tiles[y2 - 1][x1] = LEFT_BOTTOM_CORNER_TILE_CODE
        tiles[y1][x2 - 1] = RIGHT_TOP_CORNER_TILE_CODE
        tiles[y2 - 1][x2 - 1] = RIGHT_BOTTOM_CORNER_TILE_CODE


def draw_floor(tiles, room: Room):
    """Заполняет комнату полом (FLOOR_TILE_CODE).

    Args:
        tiles: карта для модификации
        room (Room): координаты комнаты
    """

    for y in range(room.y1 + 1, room.y2 - 1):
        for x in range(room.x1 + 1, room.x2 - 1):
            if 0 <= y < len(tiles) and 0 <= x < len(tiles[0]):
                tiles[y][x] = FLOOR_TILE_CODE


def render_rooms(tiles, rooms: list[Room]):
    """Рендерит все комнаты (рамки + пол).

    Args:
        tiles: карта для модификации
        rooms (List[Room]): список комнат для рендера
    """

    for room in rooms:
        draw_borders(
            tiles,
            room.x1,
            room.y1,
            room.x2,
            room.y2,
        )
        draw_floor(tiles, room)


def draw_corridors(tiles, corridors, doors=None):
    """Рисует коридоры и двери.

    Args:
        tiles: карта для модификации
        corridors (list[tuple]): координаты и размер коридора
        doors (list[tuple]): координаты и наличие двери
    """

    door_positions = set(doors or [])
    for corridor in corridors:
        x, y, width, height = corridor
        for cy in range(y, min(len(tiles), y + height)):
            for cx in range(x, min(len(tiles[0]), x + width)):
                if (cx, cy) in door_positions:
                    tiles[cy][cx] = DOOR_TILE_CODE
                else:
                    tiles[cy][cx] = CORRIDOR_TILE_CODE


def render_dungeon_map(width, height, dungeon: Dungeon, exit_x, exit_y):
    """Основная функция рендера подземелья.

    Args:
        width (int): ширина карты
        height (int): высота карты
        dungeon (Dungeon): готовое подземелье
        exit_x (int): координата X лестницы
        exit_y (int): координата Y лестницы

    Returns:
        list[list[MapTile]]: готовая карта для Level.map
    """

    tiles_list = draw_black_map(width, height)
    for y in range(height):
        tiles_list[y][0] = VERTICAL_WALL_TILE_CODE
        tiles_list[y][width - 1] = VERTICAL_WALL_TILE_CODE

    for x in range(width):
        tiles_list[0][x] = HORIZONTAL_WALL_TILE_CODE
        tiles_list[height - 1][x] = HORIZONTAL_WALL_TILE_CODE

    tiles_list[0][0] = LEFT_TOP_CORNER_TILE_CODE
    tiles_list[0][width - 1] = RIGHT_TOP_CORNER_TILE_CODE
    tiles_list[height - 1][0] = LEFT_BOTTOM_CORNER_TILE_CODE
    tiles_list[height - 1][width - 1] = RIGHT_BOTTOM_CORNER_TILE_CODE

    for y in range(1, height - 1):
        for x in range(1, width - 1):
            tiles_list[y][x] = EMPTY_TILE_CODE
    render_rooms(tiles_list, dungeon.all_rooms)
    draw_corridors(tiles_list, dungeon.corridors, dungeon.doors)
    if 0 <= exit_y < height and 0 <= exit_x < width:
        tiles_list[exit_y][exit_x] = STAIRS_TILE_CODE

    map_tiles = []
    for y, row in enumerate(tiles_list):
        map_row = []
        for x, kind in enumerate(row):
            map_row.append(MapTile(kind))
        map_tiles.append(map_row)

    return map_tiles


# TODO УЛУЧШЕНИЕ Подумать о необходимости файла тут или переносе в другой пакет

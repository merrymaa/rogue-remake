from dataclasses import dataclass
from .entities.symbols import *


@dataclass(frozen=True)
class TileRender:
    symbol: str
    color: str


TILES = {
    "horizontal_wall": TileRender(HORIZONTAL_WALL, "brown"),
    "vertical_wall": TileRender(VERTICAL_WALL, "brown"),
    "left_top_corner": TileRender(LEFT_TOP_CORNER, "brown"),
    "right_top_corner": TileRender(RIGHT_TOP_CORNER, "brown"),
    "left_bottom_corner": TileRender(LEFT_BOTTOM_CORNER, "brown"),
    "right_bottom_corner": TileRender(RIGHT_BOTTOM_CORNER, "brown"),
    "door": TileRender(DOOR, "brown"),
    "floor": TileRender(FLOOR, "dark_green"),
    "corridor": TileRender(CORRIDOR, "grey"),
    "empty": TileRender(EMPTY, "black"),
    "stairs": TileRender(STAIRS, "black_on_green"),
    "finish": TileRender(FINISH, "red"),
}

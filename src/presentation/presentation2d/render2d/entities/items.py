from dataclasses import dataclass
from .symbols import *


@dataclass(frozen=True)
class ItemRender:
    symbol: str
    color: str


ITEMS = {
    "treasure": ItemRender(TREASURE, "gold"),
    "food": ItemRender(FOOD, "light_green"),
    "elixir": ItemRender(ELIXIR, "blue"),
    "scroll": ItemRender(SCROLL, "beige"),
    "weapon": ItemRender(WEAPON, "purple"),
    "key": ItemRender("~", "cyan"),
}

# TODO Разобраться с ключом

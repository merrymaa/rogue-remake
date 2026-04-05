from dataclasses import dataclass
from .symbols import *


@dataclass(frozen=True)
class PlayerRender:
    symbol: str
    color: str


PLAYER = {
    "player": PlayerRender(PLAYER, "yellow"),
}

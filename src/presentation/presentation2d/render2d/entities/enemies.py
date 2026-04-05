from dataclasses import dataclass
from .symbols import *


@dataclass(frozen=True)
class EnemyRender:
    symbol: str
    color: str


ENEMIES = {
    "zombie": EnemyRender(ZOMBIE, "light_green"),
    "vampire": EnemyRender(VAMPIRE, "red"),
    "ghost": EnemyRender(GHOST, "white"),
    "ogre": EnemyRender(OGRE, "yellow"),
    "snake": EnemyRender(SNAKE, "white"),
    "mimic": EnemyRender(MIMIC, "white"),
}

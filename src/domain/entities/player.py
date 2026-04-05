from application.tail_for_render import PLAYER_TILE_CODE
from .backpack import Backpack
from .gameobject import Creature
from .weapon import Weapon


class Player(Creature):
    """Главный герой.

    Управляется клавишами WASD.

    Attributes:
        name (str): имя героя
        max_health (int): максимальное здоровье
        health (int): текущее здоровье
        dexterity (int): ловкость
        strength (int): сила
        weapon (Weapon): текущее оружие
        backpack (Backpack): рюкзак
        asleep (bool): спит ли (не действует)
        paralysis (bool): парализован (не действует)
        dexterity_bonus (int): временные бонусы DEX от эликсиров
        strength_bonus (int): временные бонусы STR от эликсиров
        max_health_bonus (int): временные бонусы HP от эликсиров
        buffs (dict): активные баффы
    """

    """Стартовые характеристики игрока."""
    START_HP = 500
    MAX_START_HP = 500
    START_DEXTERITY = 70
    START_STRENGTH = 70

    def __init__(self, name, x, y):
        """Инициализирует игрока перед началом игры.

        Args:
            name (str): имя героя
            x (int): Начальная координата X
            y (int): Начальная координата Y
        """

        super().__init__(x, y)
        self.name = name or "Герой"
        self.max_health = None
        self.asleep = False
        self.weapon = Weapon(0, 0)
        self.backpack = Backpack()
        self.paralysis = False
        self.dexterity_bonus = 0
        self.strength_bonus = 0
        self.max_health_bonus = 0
        self.buffs = {}

    def start_game(self):
        """Инициализирует характеристики для новой игры."""

        self.health = self.START_HP
        self.max_health = self.MAX_START_HP
        self.dexterity = self.START_DEXTERITY
        self.strength = self.START_STRENGTH + self.weapon.strength
        self.set_kind(PLAYER_TILE_CODE)
        self.active = True

    def update_buffs(self):
        """Уменьшает длительность баффов каждый ход."""
        for stat, turns in list(self.buffs.items()):
            self.buffs[stat] = turns - 1
            if self.buffs[stat] <= 0:

                if stat == "DEXTERITY":
                    self.dexterity -= self.dexterity_bonus
                    self.dexterity_bonus = 0
                elif stat == "STRENGTH":
                    self.strength -= self.strength_bonus
                    self.strength_bonus = 0
                elif stat == "MAX_HEALTH":
                    self.max_health -= self.max_health_bonus
                    self.health = min(self.health, self.max_health)
                    self.max_health_bonus = 0
                del self.buffs[stat]

import random
from enum import Enum

from config import (
    BASIC_HIT_CHANCE,
    NORMAL_DEXTERITY,
    FACTOR_DEXTERITY,
    BASIC_DAMAGE,
    NORMAL_STRENGTH,
    FACTOR_STRENGTH,
    MAX_MINUS_HP,
    FACTOR_MINUS_HP,
    SLEEP_CHANCE,
    LOOT_HP_FACTOR,
    LOOT_STR_FACTOR,
    LOOT_DEXT_FACTOR,
    LOOT_HOST_FACTOR,
)
from .entities.enemy import Enemy, Vampire, Ogre, Snake
from .entities.item import Treasure
from .entities.player import Player


# TODO Перенести в файл определения движения
class Turn(Enum):
    """Перечисление очередности ходов в бою."""

    PLAYER_TURN = 1
    ENEMY_TURN = 2


class Combat:
    """
    Класс боя.

    Обрабатывает одиночный обмен атаками между героем и монстром.
    Рассчитывает шанс попадания, урон и применяет его к цели.

    Args:
        player (Player): герой, участвующий в бою.
        enemy (Enemy): монстр, участвующий в бою.
        current_turn (Turn): чья очередь ходить (PLAYER_TURN или ENEMY_TURN).
    """

    def __init__(
        self, player: Player, enemy: Enemy, treasure: Treasure, current_turn: Turn
    ):
        """
        Инициализирует боевую систему и определяет нападающего/защищающегося.

        Args:
            player (Player): герой.
            enemy (Enemy): монстр.
            current_turn (Turn): текущий ход.
        """

        self.player = player
        self.enemy = enemy
        self.treasure = treasure
        self.current_turn = current_turn
        if self.current_turn == Turn.PLAYER_TURN:
            self.attacker = self.player
            self.defender = self.enemy
            self.weapon_strength = (
                player.weapon.strength if player.weapon.strength else 0
            )
        else:
            self.attacker = self.enemy
            self.defender = self.player

    def attack(self):
        """
        Выполняет полный цикл атаки: проверка попадания → расчет урона → применение.

        Изменяет здоровье защищающегося (self.defender.health).
        """
        if self.current_turn == Turn.PLAYER_TURN:
            if self.check_hit_chance() and self.player.asleep is False:
                self.defender.health -= self.calculate_damage()
            if self.defender.health <= 0:
                self.treasure.cost += self.calculate_loot()
                self.player.first_strike = True  # TODO Или лучше после боя, если сбежал
                self.player.asleep = False
        else:
            if self.check_hit_chance():
                if isinstance(self.attacker, Vampire):
                    self.defender.health -= self.calculate_damage()
                    self.player.max_health -= MAX_MINUS_HP * FACTOR_MINUS_HP
                elif isinstance(self.attacker, Ogre):
                    self.defender.health -= self.calculate_damage()
                elif isinstance(self.attacker, Snake):
                    if self.player.asleep:
                        self.player.asleep = False
                    self.defender.health -= self.calculate_damage()
                    if random.randint(0, 99) < SLEEP_CHANCE:
                        self.player.asleep = True
                else:
                    self.defender.health -= self.calculate_damage()
                # TODO смерть героя, смена бьющего

    # def check_hit_chance(self):
    #     """
    #     Проверяет попадание атаки по рассчитанному шансу.
    #
    #     Returns:
    #         bool: True если попал, False если промах.
    #     """
    #
    #     is_hit = False
    #     chance = BASIC_HIT_CHANCE
    #     if self.current_turn == Turn.PLAYER_TURN:
    #         if isinstance(self.defender, Vampire) and self.player.first_strike:
    #             chance = 0
    #         else:
    #             chance += max(5, min(95, self.calculate_hit_chance()))
    #         if self.player.first_strike:
    #             self.player.first_strike = False
    #     else:
    #         chance += max(5, min(95, self.calculate_hit_chance()))
    #     if isinstance(self.attacker, Ogre):
    #         if not self.attacker.rest_after_strike:
    #             is_hit = True
    #             self.attacker.rest_after_strike = True
    #         else:
    #             self.attacker.rest_after_strike = False
    #     else:
    #         if random.randint(0, 99) < chance:
    #             is_hit = True
    #     return is_hit

    def calculate_hit_chance(self):
        """
        Рассчитывает шанс попадания атаки в процентах.

        Формула: BASIC_HIT_CHANCE + (ловкость_атакующего - ловкость_цели - NORMAL_DEXTERITY) * FACTOR_DEXTERITY

        Returns:
            int: шанс попадания (5-95%).
        """

        return int(
            (self.attacker.dexterity - self.defender.dexterity - NORMAL_DEXTERITY)
            * FACTOR_DEXTERITY
        )

    def calculate_damage(self):
        """
        Рассчитывает урон атаки.

        Формула: BASIC_DAMAGE + (сила_атакующего + оружие(если герой) - NORMAL_STRENGTH) * FACTOR_STRENGTH

        Returns:
            int: урон атаки.
        """
        damage = BASIC_DAMAGE
        if self.current_turn == Turn.PLAYER_TURN:
            if isinstance(self.attacker, Vampire):
                damage += int(
                    (self.attacker.strength + self.weapon_strength - NORMAL_STRENGTH)
                    * FACTOR_STRENGTH
                )
        else:
            damage += int((self.attacker.strength - NORMAL_STRENGTH) * FACTOR_STRENGTH)
        return damage

    def calculate_loot(self):
        loot = (
            self.enemy.health * LOOT_HP_FACTOR
            + self.enemy.strength * LOOT_STR_FACTOR
            + self.enemy.dexterity * LOOT_DEXT_FACTOR
            + self.enemy.hostility * LOOT_HOST_FACTOR
            + random.randint(0, 19)
        )
        return loot

        # TODO Понять как добавлять жизнь во время боя и надо ли это

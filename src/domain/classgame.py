from math import sqrt

from application.tail_for_render import *
from application.view_models import (
    WorldView,
    TileView,
    EntityView,
    HUDView,
    BackpackSlotView,
)
from config import *
from datalayer import save_manager
from domain.entities.backpack import Backpack
from domain.entities.enemy import *
from domain.entities.map_tile import Tile, Map
from domain.entities.player import Player
from domain.generation.level import Level


class Game:
    def __init__(self):
        self.message_lines = []
        self.pending_item_type = None
        self.player = None  # Player()
        self.treasure = 0  # золото
        self.num_of_level = None
        self.level = Level()
        self.running = True
        self.message = ""
        self.level.entities = []
        self.level.map = None
        self.difficulty_factor = 1.0 # Коэффициент сложности (1.0 = норма)
        self.check_counter = 0
        self.level_update_diff = 10 # каждые n ходов проверяем баланс
        self.player_hits_dealt = 0  # Сколько ударов нанес игрок,
        self.player_hits_received = 0  # Сколько ударов получил игрок
        # два счётчика сверху сбрасываем в процессе игры, два аналогичных снизу нет.
        self.statistics = {
            "treasure_count": 0,
            "current_level": 0,
            "defeated_enemies": 0,
            "food_consumed": 0,
            "elixirs_drunk": 0,
            "scrolls_read": 0,
            "hits_dealt": 0,
            "hits_received": 0,
            "cells_moved": 0,
        }
        self.game_win = False
        self.fog_of_war = True

    def new_game(self):
        self.num_of_level = 1
        self.level = Level()
        self.level.player_name = "Герой"
        self.level.generate_level()
        self.player = self.level.player
        self.player.backpack = Backpack()
        self.treasure = 0
        self.running = True
        self.game_win = False
        self.update_message("")

    def load_game(self, filename):
        data = save_manager.load_game_data(filename)
        if data:
            self.player = data["player"]
            self.level = data["level"]
            self.treasure = data.get("treasure", 0)
            self.num_of_level = data.get("num_of_level", 1)
            self.statistics = data.get("statistics", {})
            self.difficulty_factor = data.get("df", 1.0)
            self.check_counter = data.get("cc", 0)
            self.level_update_diff = data.get("lud", 1)
            self.player_hits_dealt = data.get("phd", 0)
            self.player_hits_received = data.get("phr", 0)
            self.message = "Игра загружена!"
            return True
        else:
            self.message = "Ошибка загрузки сохранения."
            return False

    def save_game(self):
        game_state = {
            "player": self.player,
            "level": self.level,
            "treasure": self.treasure,
            "num_of_level": self.num_of_level,
            "statistics": self.statistics,
            "df": self.difficulty_factor,
            "cc": self.check_counter,
            "lud": self.level_update_diff,
            "phd": self.player_hits_dealt,
            "phr": self.player_hits_received,
        }

        status = save_manager.save_game_data(game_state)
        if status:
            self.update_message("Игра сохранена")
        else:
            self.update_message("Ошибка сохранения")

    def game_over(self):
        self.running = False

    def next_level(self) -> None:
        """Переход на следующий уровень"""
        self.num_of_level += 1
        next_level = Level()
        next_level.generate_level()
        next_level.player_name = self.level.player_name
        self.level.player_x = next_level.player_x
        self.level.player_y = next_level.player_y
        self.player.x = next_level.player_x
        self.player.y = next_level.player_y
        self.level = next_level
    def victory(self) -> None:
        save_manager.add_record(self.level.player_name, self.statistics)
        new_level = self.level.generate_victory_level(self.player)
        self.level = new_level
        self.level.player = self.player
        self.update_message("Вы выбрались из подземелья")
        self.game_win = True

    def update_message(self, text):
        self.message = text

    def can_move(self, entity, dx: int, dy: int) -> bool:
        """Проверяет, может ли сущность переместиться на dx, dy."""
        x, y = entity.x, entity.y
        nx, ny = x + dx, y + dy

        map_h = len(self.level.map.tiles)
        map_w = len(self.level.map.tiles[0])
        if not (0 <= nx < map_w and 0 <= ny < map_h):
            if entity is self.player:
                self.update_message("Дальше — пустота.")  # !!!!!!!!!!!!!!!!!!!!!
            return False

        tile = self.level.map.tiles[ny][nx]

        WALL_TILES = {
            HORIZONTAL_WALL_TILE_CODE,
            VERTICAL_WALL_TILE_CODE,
            LEFT_TOP_CORNER_TILE_CODE,
            RIGHT_TOP_CORNER_TILE_CODE,
            LEFT_BOTTOM_CORNER_TILE_CODE,
            RIGHT_BOTTOM_CORNER_TILE_CODE,
        }

        WALKABLE_TILES = {
            FLOOR_TILE_CODE,
            CORRIDOR_TILE_CODE,
            DOOR_TILE_CODE,
            STAIRS_TILE_CODE,
        }

        if tile.kind not in WALKABLE_TILES:
            # if entity is self.player:
            #     if tile.kind in WALL_TILES:
            #         # self.update_message("Вы упираетесь в стену.")
            #         self.add_to_message("") # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
            #     else:
            #         # self.update_message("Препятствие!")
            #         self.add_to_message("") #                   !!!!!!!!!!!!!!!!!!
            return False
        # if tile.kind == DOOR_TILE_CODE:
        #     if entity is self.player:
        #         self.update_message("Дверь закрыта.")
        #     return False

        # проверка столкновения монстра с игроком
        if isinstance(entity, Enemy):
            if nx == self.player.x and ny == self.player.y:
                return False

        # Проверка столкновений игрока с другими существами
        for e in self.level.entities:
            if e is entity:
                continue
            if e.x == nx and e.y == ny:
                if isinstance(e, Enemy):
                    # if entity is self.player:
                    #     # self.update_message(f"Путь закрыт существом: {e.name}.")
                    #     self.add_to_message("")  # Для отображения всех данных разом !!!!!!!!!!!!!!!!!!!!!!!
                    return False

        return True

    def try_move_entity(self, entity, dx: int, dy: int):
        """Двигает сущность, если движение возможно."""

        if not self.can_move(entity, dx, dy):
            return

        # вычисляем новые координаты
        nx, ny = entity.x + dx, entity.y + dy
        entity.move(dx, dy)

        # если это игрок — проверяем, есть ли предмет
        if entity is self.player:
            self.statistics["cells_moved"] += 1
            self.update_difficulty()

            self.check_for_item(nx, ny)

        # self.update_message("")

    def check_for_item(self, x: int, y: int):
        """Проверяет наличие предметов на указанной позиции и пытается их подобрать.

        Проходит по всем сущностям уровня, находит предметы в координатах (x, y),
        определяет их тип и добавляет в рюкзак игрока. Удаляет подобранный предмет
        из мира и показывает соответствующее сообщение.

        Args:
            x (int): координата X на карте.
            y (int): координата Y на карте.
        """

        for item in list(self.level.entities):
            if getattr(item, "kind", "") and item.x == x and item.y == y:
                item_type = self.player.backpack.get_item_type(item)
                if item_type and self.player.backpack.add_item(item):
                    self.level.entities.remove(item)
                    self.update_message(
                        f"Вы подобрали {getattr(item, 'name', item.kind)}."
                    )
                else:
                    self.update_message(
                        f"Рюкзак полон! Не удалось подобрать {getattr(item, 'name', item.kind)}."
                    )

    def handle_command(self, cmd: str):
        """Обработка команд от пользователя из слоя presentation"""
        self.update_message("") # сброс ранее сохраненных сообщений
        self.check_level()
        if cmd is None:
            return
        # if self.game_win:
        #     return

        if cmd in ["use_weapon", "use_food", "use_elixir", "use_scroll"]:
            item_type = cmd.replace("use_", "")
            self.message_lines = self.player.backpack.show_inventory_menu(item_type)
            self.pending_item_type = item_type
            self.message = ""
            return

        if hasattr(self, "pending_item_type") and cmd.isdigit():
            index = int(cmd) - 1
            item_type = self.pending_item_type
            if cmd == "0" and item_type == "weapon":
                if self.player.weapon and self.player.weapon.strength > 0:
                    if self.player.backpack.add_item(self.player.weapon):
                        self.player.weapon = None
                        self.message = "Оружие убрано в рюкзак."
                    else:
                        self.message = "Рюкзак полон."
                else:
                    self.message = "У вас нет оружия."
                self.pending_item_type = None
                self.message_lines = []
                return

            item = self.player.backpack.select_item(item_type, index)
            if item:
                self.use_backpack_item(item_type, index)
            else:
                self.message = "Пусто!"

            self.pending_item_type = None
            self.message_lines = []
            return

        if cmd == "save_game":
            self.save_game()
            return

        if cmd == "fog_of_war":
            self.fog_of_war = not self.fog_of_war
            return

        if cmd == "print_balance":
            self.message = f'Коэффициент сложности (автоподстройка): {str(self.difficulty_factor)}'
            return

        if self.player.health > 0:
            # движение: вынести "текстовые команды" в application, импортировать переменные сюда и в слой presentation2d
            if (
                self.player.paralysis == False
            ):  # проверка, не парализован ли игрок змеей
                self.message_lines = []
                self.pending_item_type = None
                self.player.update_buffs()
                if cmd == "move_up":
                    self.attack(self.player, 0, -1)
                    self.try_move_entity(self.player, 0, -1)
                elif cmd == "move_down":
                    self.attack(self.player, 0, 1)
                    self.try_move_entity(self.player, 0, 1)
                elif cmd == "move_left":
                    self.attack(self.player, -1, 0)
                    self.try_move_entity(self.player, -1, 0)
                elif cmd == "move_right":
                    self.attack(self.player, 1, 0)
                    self.try_move_entity(self.player, 1, 0)
            self.player.paralysis = False

            self.check_level()

            # вычисление, входит ли персонаж в зону враждебности монстра
            for monster in self.level.monsters:
                self.check_hunter(monster)

            # действия монстров после хода игрока
            self.move_monsters()
        else:  # игрок погиб
            self.game_over()

    def check_level(self) -> None:
        """"Проверка текущего уровня, переход на следующий уровень"""
        if self.player.x == self.level.exit_x and self.player.y == self.level.exit_y and self.num_of_level >= 21:
            self.victory()
            return
        if self.player.x == self.level.exit_x and self.player.y == self.level.exit_y:
            self.next_level()

    def attack(self, entity, x, y) -> None:
        """ "Функция атаки: entity - атакующая сторона
        Args:
            entity - сущность (игрок или монстр)
            x, y - вектор смещения
        """
        # координаты entity после смещения
        new_x = entity.x + x
        new_y = entity.y + y

        # паттерн атаки для игрока
        if isinstance(entity, Player):
            current_monster = None
            for monster in self.level.monsters:
                if new_x == monster.x and new_y == monster.y:  # атака возможна
                    current_monster = monster
                    break
            if not current_monster:  # если монстра для атаки нет - return
                return
            if self.check_hit_chance(entity, current_monster):  # атака игроком монстра
                current_monster.health -= self.calculate_damage(entity)
                # current_monster.health -= 500  # временный урон для отладки !!!!!!!!!!!!!!!!!!!!!!!!
                self.add_to_message(f"Успешный удар по {current_monster.kind}")
                self.statistics["hits_dealt"] += 1
            else:
                self.add_to_message(f"Неуспешный удар по {current_monster.kind}")

        else:  # паттерн атаки для монстров
            battle_cords = [
                (entity.x, entity.y + 1),
                (entity.x, entity.y - 1),
                (entity.x + 1, entity.y),
                (entity.x - 1, entity.y),
            ]
            if (self.player.x, self.player.y) in battle_cords:
                if self.check_hit_chance(entity, self.player):
                    damage = self.calculate_damage(entity)
                    self.player.health -= damage
                    self.statistics["hits_received"] += 1
                    if isinstance(entity, Snake):  # паралич игрока
                        if entity.do_paralise():
                            self.player.paralysis = True
                            self.add_to_message(
                                f"{entity.kind} нанес парализующий удар"
                            )
                        else:
                            self.add_to_message(f"{entity.kind} нанес удар")
                    else:
                        self.add_to_message(f"{entity.kind} нанес удар")
                else:
                    self.add_to_message(f"{entity.kind} промахнулся")

    def calculate_damage(self, entity) -> int:
        """
        Рассчитывает урон атаки игроком или монстром
        Формула: BASIC_DAMAGE + (сила_атакующего + оружие(если герой) - NORMAL_STRENGTH) * FACTOR_STRENGTH
        Returns:
            int: урон атаки.
        """
        damage = BASIC_DAMAGE
        if isinstance(entity, Vampire):
            damage += int((entity.strength + NORMAL_STRENGTH) * FACTOR_STRENGTH)

        elif isinstance(entity, Player):
            if not self.player.weapon:
                weapon_damage = 0
            else:
                weapon_damage = self.player.weapon.strength
            damage += int(
                (entity.strength + weapon_damage - NORMAL_STRENGTH) * FACTOR_STRENGTH
            )

        else:
            damage += int((entity.strength - NORMAL_STRENGTH) * FACTOR_STRENGTH)

        # балансировка
        if isinstance(entity, Player):
            damage = int(damage / self.difficulty_factor)
        else:
            damage = int(damage * self.difficulty_factor)

        return max(1, damage)

    def check_hit_chance(self, fighter, target) -> bool:
        """
        Проверяет попадание атаки по рассчитанному шансу.
        Returns:
            bool: True если попал, False если промах.
        """
        is_hit = False
        chance = BASIC_HIT_CHANCE
        if isinstance(target, Vampire) and not target.first_knock:
            # self.message += "| Первый удар по вампиру | "
            chance = 0
            target.first_knock = True
        elif isinstance(fighter, Enemy) and not fighter.first_contact:
            # self.add_to_message("Первый контакт, удара быть не должно")
            chance = 0
            fighter.first_contact = True

        elif isinstance(fighter, Ogre) and fighter.rest_after_strike:
            chance = 0
            fighter.rest_after_strike = False
        else:
            chance += max(5, min(95, self.calculate_hit_chance(fighter, target)))

        if random.randint(0, 99) < chance:
            is_hit = True
        return is_hit

    @staticmethod
    def calculate_hit_chance(fighter, target) -> int:
        """
        Рассчитывает шанс попадания атаки в процентах.
        fighter - тот кто атакует (игрок или монстр)
        target - тот, кого атакуют (игрок или монстр)
        Формула: BASIC_HIT_CHANCE + (ловкость_атакующего - ловкость_цели - NORMAL_DEXTERITY) * FACTOR_DEXTERITY
        Returns:
            int: шанс попадания (5-95%).
        """
        return int(
            (fighter.dexterity - target.dexterity - NORMAL_DEXTERITY) * FACTOR_DEXTERITY
        )

    def check_hunter(self, monster) -> None:
        """ "Функция проверяет, входит ли игрок в зону враждебности монстра и включает режим преследования"""
        # определяю зону враждебности монстра
        x_min = monster.x - monster.hostility
        x_max = monster.x + monster.hostility
        y_min = monster.y - monster.hostility
        y_max = monster.y + monster.hostility
        if x_min <= self.player.x <= x_max and y_min <= self.player.y <= y_max:
            monster.behaviour = True  # монстр начинает преследовать игрока
            monster.active = True  # отключаем исчезновение монстра (для привидения)

            if isinstance(monster, Mimic):
                monster.kind = monster.kind_true
                monster.masked = False
        else:
            if isinstance(monster, Mimic):
                monster.kind = monster.kind
                monster.masked = True

    def move_monsters(self) -> None:
        """ "Выполняет действия всех монстров, передвижение и атака"""
        for monster in self.level.monsters:
            if monster.behaviour:  # проверка режима преследования
                new_cords = self.monster_hunting(monster)
                self.try_move_entity(monster, new_cords[0], new_cords[1])
                self.attack(monster, new_cords[0], new_cords[1])
                if new_cords == (
                    0,
                    0,
                ):  # если монстр не может сделать шаг ближе к игроку, поведение становится обычным
                    monster.behaviour = False

            else:  # обычное перемещение монстра
                new_cords = monster.get_vector(self.level.dungeon.rooms)
                for _ in range(10):
                    if self.can_move(monster, *new_cords):
                        self.try_move_entity(monster, *new_cords)
                        break
                    else:
                        monster.change_vector(self.level.dungeon.rooms)
                        new_cords = monster.get_vector(self.level.dungeon.rooms)

        # проверяю уровень здоровья монстра, если <= 0 - удаляем его
        for monster in self.level.monsters:
            if monster.health <= 0:
                self.statistics["defeated_enemies"] += 1
                loot = self.calculate_loot(monster)
                self.treasure += loot
                self.update_message(f"{monster.kind} убит. Вы получили {loot} золота")
        self.level.monsters = list(filter(lambda m: m.health > 0, self.level.monsters))
        self.level.entities = [
            e for e in self.level.entities if getattr(e, "health", 1) > 0
        ]

    @staticmethod
    def calculate_loot(monster) -> int:
        """ "Функция возвращает количество сокровищ, полущенных после гибели монстра"""
        loot = (
            monster.dexterity * LOOT_DEXT_FACTOR
            + monster.BASIC_HEALTH * LOOT_HP_FACTOR
            + monster.strength * LOOT_STR_FACTOR
            + random.randint(1, 20)
        )
        return int(loot)

    @staticmethod
    def distance(x1, y1, x2, y2) -> float:
        """ "Возвращает евклидово расстояние между двумя точками"""
        return sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)

    def monster_hunting(self, monster) -> tuple[int, int]:
        """ "Возвращает вектор перемещения для монстра в режиме преследования игрока"""
        directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        best_x, best_y = 0, 0
        best_distance = self.distance(
            monster.x, monster.y, self.player.x, self.player.y
        )

        for dx, dy in directions:
            new_x = monster.x + dx
            new_y = monster.y + dy

            if self.can_move(monster, dx, dy):
                # Рассчитываем новое расстояние до игрока
                new_distance = self.distance(new_x, new_y, self.player.x, self.player.y)
                if new_distance < best_distance:
                    best_distance = new_distance
                    best_x, best_y = dx, dy
        return best_x, best_y

    @staticmethod
    def log_to_file(message: str, filename: str = "log.txt") -> None:
        """ "Функция логирования для отладки"""
        with open(filename, "a", encoding="utf-8") as f:
            f.write(message + "\n")

    def add_to_message(self, text: str) -> None:
        """ "Добавляет к информированному сообщению строку"""
        self.message += " >> " + text

    def create_map(self):
        tiles = [
            [Tile(True, True, FLOOR_TILE_CODE) for _ in range(self.level.width)]
            for _ in range(self.level.height)
        ]
        return Map(tiles)

    def update_fow(self):
        """Пересчитывает видимость на карте."""
        px, py = self.player.x, self.player.y
        for row in self.level.map.tiles:
            for tile in row:
                tile.visible = False

        self.level.map.tiles[py][px].visible = True
        self.level.map.tiles[py][px].explored = True

        for octant in range(8):
            self._cast_light(
                cx=px,
                cy=py,
                row=1,
                start=1.0,
                end=0.0,
                radius=RADIUS_OF_FOW,
                octant=octant,
            )

    def _cast_light(self, cx, cy, row, start, end, radius, octant):
        """Вспомогательная функция для FOW."""
        if start < end:
            return

        radius_sq = radius * radius

        for j in range(row, radius + 1):
            dx, dy = -j - 1, -j
            blocked = False

            while dx <= 0:
                dx += 1
                X, Y = cx, cy
                if octant == 0:
                    X += dx
                    Y += dy
                elif octant == 1:
                    X += dy
                    Y += dx
                elif octant == 2:
                    X += dy
                    Y -= dx
                elif octant == 3:
                    X += dx
                    Y -= dy
                elif octant == 4:
                    X -= dx
                    Y -= dy
                elif octant == 5:
                    X -= dy
                    Y -= dx
                elif octant == 6:
                    X -= dy
                    Y += dx
                elif octant == 7:
                    X -= dx
                    Y += dy

                if not (
                    0 <= Y < len(self.level.map.tiles)
                    and 0 <= X < len(self.level.map.tiles[0])
                ):
                    continue

                l_slope, r_slope = (dx - 0.5) / (dy + 0.5), (dx + 0.5) / (dy - 0.5)

                if start < r_slope:
                    continue
                if end > l_slope:
                    break

                if dx * dx + dy * dy < radius_sq:
                    tile = self.level.map.tiles[Y][X]
                    tile.visible = True
                    tile.explored = True

                if blocked:
                    if not self.level.map.tiles[Y][X].transparent:
                        new_start = r_slope
                        continue
                    else:
                        blocked = False
                        start = new_start
                else:
                    if not self.level.map.tiles[Y][X].transparent and j < radius:
                        blocked = True
                        self._cast_light(cx, cy, j + 1, start, l_slope, radius, octant)
                        new_start = r_slope

            if blocked:
                break

    def update_difficulty(self):
        self.check_counter += 1
        if self.check_counter < self.level_update_diff:
            return

        self.check_counter = 0
        max_hp = max(getattr(self.player, "max_health", 100), 1)
        hp_percent = self.player.health / max_hp
        has_combat = (self.player_hits_dealt > 0 or self.player_hits_received > 0)

        if not has_combat:
            if hp_percent > 0.45:
                return
            else:
                ratio = 0.0
        else:
            received = max(1, self.player_hits_received)
            ratio = self.player_hits_dealt / received

        old_difficulty = self.difficulty_factor

        if ratio > 2.1 and hp_percent > 0.70:
            self.difficulty_factor += 0.05

        elif ratio < 0.8 or hp_percent < 0.35:
            self.difficulty_factor -= 0.05

        self.difficulty_factor = max(0.5, min(2.5, self.difficulty_factor))

        if abs(self.difficulty_factor - old_difficulty) > 0.001:
            if self.difficulty_factor > old_difficulty:
                self.message = "Тьма сгущается..."
            else:
                self.message = "Стало немного светлее..."

        self.player_hits_dealt = 0
        self.player_hits_received = 0


    def to_view(self) -> WorldView:
        # self.log_to_file(f"game_win: {self.game_win}")
        # if self.game_win:
        #     self.log_to_file("return to_view")
        #     return WorldView(            tiles=[],
        #             entities=[],
        #             hud=HUDView(0, 0, 0, 0, 0, 0, "", [], ""),
        #             message="Вы выиграли! Нажмите ESC для выхода",
        #             menu_lines=[])

        if not self.level.map:
            self.level.map = self.create_map()

        if self.fog_of_war:
            self.update_fow()
        else:
            for row in self.level.map.tiles:
                for tile in row:
                    tile.visible = True
                    tile.explored = True

        tiles = []
        for y, row in enumerate(self.level.map.tiles):
            tiles_row = []
            for x, tile in enumerate(row):
                tiles_row.append(
                    TileView(
                        kind=tile.kind, visible=tile.visible, explored=tile.explored
                    )
                )
            tiles.append(tiles_row)

        entities = []
        all_entities = [self.player] + self.level.entities

        for e in all_entities:
            if not (hasattr(e, "kind") and e.kind):
                continue

            try:
                tile_under = self.level.map.tiles[e.y][e.x]
            except IndexError:
                continue

            if e == self.player or tile_under.visible:
                entities.append(EntityView(e.x, e.y, e.kind))

        weapon_name = (
            getattr(self.player.weapon, "name", "Кулаки")
            if self.player.weapon
            else "Кулаки"
        )

        buff_timers = ""
        if self.player.buffs:
            for stat, turns in self.player.buffs.items():
                if turns > 0:
                    stat_name = {
                        "DEXTERITY": "Dex",
                        "STRENGTH": "Str",
                        "MAX_HEALTH": "HP",
                    }.get(stat, stat)
                    buff_timers += f"{stat_name}:{turns}"

        backpack_slots = []
        for item_type, items in self.player.backpack.items.items():
            if items:
                preview = ", ".join(
                    [getattr(item, "name", item.kind) for item in items[:2]]
                )
                backpack_slots.append(
                    BackpackSlotView(
                        type=item_type,
                        count=len(items),
                        items_preview=preview + ("..." if len(items) > 2 else ""),
                    )
                )

        hud = HUDView(
            level=self.num_of_level,
            treasure=self.treasure,
            hp=getattr(self.player, "health", 500),
            hp_max=getattr(self.player, "max_health", 500),
            dexterity=getattr(self.player, "dexterity", 70),
            strength=self.player.strength
            + (self.player.weapon.strength if self.player.weapon else 0),
            weapon=weapon_name,
            backpack_slots=backpack_slots,
            buffs=buff_timers.strip(),
        )

        if not hasattr(self, "pending_item_type") or self.pending_item_type is None:
            self.message_lines = []

        return WorldView(
            tiles=tiles,
            entities=entities,
            hud=hud,
            message=self.message,
            menu_lines=getattr(self, "message_lines", []),
        )

    def use_backpack_item(self, item_type, index):
        """Применяет эффект выбранного предмета из рюкзака.

        Обрабатывает использование еды (лечение), эликсиров и свитков (баффы),
        экипирует оружие (сбрасывает старое на пол). Удаляет расходуемые предметы
        из рюкзака и обновляет статистику.

        Args:
            item_type (str): тип предмета ('food', 'elixir', 'scroll', 'weapon')
            index (int): индекс предмета в слоте рюкзака
        """

        item = self.player.backpack.select_item(item_type, index)
        item_name = getattr(item, "name", item.kind)

        if item_type == "food":
            heal = item.value
            old_hp = self.player.health
            self.player.health = min(self.player.max_health, self.player.health + heal)
            self.statistics["food_consumed"] += 1
            self.message = f"{item_name}: +{heal} HP ({old_hp}→{self.player.health})"

        elif item_type == "elixir":

            if hasattr(item, "subtype") and item.subtype:
                if item.subtype == "DEXTERITY":
                    self.player.dexterity_bonus += item.value
                    self.player.dexterity += item.value
                    self.player.buffs["DEXTERITY"] = item.time
                    self.message = (
                        f"{item_name}: Dex +{item.value} на {item.time} ходов"
                    )

                elif item.subtype == "STRENGTH":
                    self.player.strength_bonus += item.value
                    self.player.strength += item.value
                    self.player.buffs["STRENGTH"] = item.time
                    self.message = (
                        f"{item_name}: Str +{item.value} на {item.time} ходов"
                    )

                elif item.subtype == "MAX_HEALTH":
                    self.player.max_health_bonus += item.value
                    self.player.max_health += item.value
                    self.player.health += item.value
                    self.player.buffs["MAX_HEALTH"] = item.time
                    self.message = (
                        f"{item_name}: MaxHP +{item.value} на {item.time} ходов"
                    )
            self.statistics["elixirs_drunk"] += 1

        elif item_type == "scroll":

            if hasattr(item, "subtype") and item.subtype:
                if item.subtype == "DEXTERITY":
                    old_dex = self.player.dexterity
                    self.player.dexterity += item.value
                    self.message = f"{item_name}: Dex {old_dex}→{self.player.dexterity}"

                elif item.subtype == "STRENGTH":
                    old_str = self.player.strength
                    self.player.strength += item.value
                    self.message = f"{item_name}: Str {old_str}→{self.player.strength}"

                elif item.subtype == "MAX_HEALTH":
                    old_max = self.player.max_health
                    self.player.max_health += item.value
                    self.player.health += item.value
                    self.message = (
                        f"{item_name}: MaxHP {old_max}→{self.player.max_health}"
                    )
            self.statistics["scrolls_read"] += 1

        elif item_type == "weapon":
            old_weapon = (
                getattr(self.player.weapon, "name", "Кулаки")
                if self.player.weapon
                else "Кулаки"
            )

            if self.player.weapon and self.player.weapon.strength > 0:
                drop_x, drop_y = self._find_drop_position()
                self.player.weapon.x = drop_x
                self.player.weapon.y = drop_y
                self.level.entities.append(self.player.weapon)
                self.message += f"Оружие сброшено на пол)"

            self.player.weapon = item
            self.message = f"Оружие: {old_weapon} → {item_name}"

        self.player.backpack.del_item(item_type, index)
        self.pending_item_type = None
        self.message_lines = []

    def _find_drop_position(self):
        """Находит свободную соседнюю клетку для сброса оружия.

        Ищет первую проходимую клетку среди 8 соседних позиций вокруг игрока.
        Используется при экипировке нового оружия — старое сбрасывается на пол.
        Если свободных клеток нет, возвращает текущую позицию игрока.

        Returns:
            tuple[int, int]: координаты (x, y) для сброса оружия.
        """

        player = self.player
        directions = [
            (0, 1),
            (1, 0),
            (0, -1),
            (-1, 0),
            (1, 1),
            (1, -1),
            (-1, 1),
            (-1, -1),
        ]

        for dx, dy in directions:
            nx, ny = player.x + dx, player.y + dy
            if (
                0 <= nx < len(self.level.map.tiles[0])
                and 0 <= ny < len(self.level.map.tiles)
                and self.can_move(player, dx, dy)
            ):
                return nx, ny

        return player.x, player.y

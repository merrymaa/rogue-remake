import random

from application.tail_for_render import (
    FLOOR_TILE_CODE,
    CORRIDOR_TILE_CODE,
    STAIRS_TILE_CODE,
    DOOR_TILE_CODE,
)
from config import (
    PLAYS_FIELD_WIDTH,
    PLAYS_FIELD_HEIGHT,
    LEVEL_UPDATE_DIFFICULTY,
    MAX_MONSTERS_PER_LEVEL,
    MAX_ITEMS_PER_LEVEL,
)
from domain.entities.elixir import (
    Rapid,
    Rat,
    Spider,
    Berserk,
    Fire,
    Troll,
    Live,
    Blood,
    Bone,
)
from domain.entities.enemy import Zombie, Vampire, Ghost, Ogre, Snake, Mimic
from domain.entities.food import Ration, Bread, Jelly, Porridge, Fruit
from domain.entities.map_tile import Tile, Map
from domain.entities.player import Player
from domain.entities.scroll import (
    Wind,
    Acrobat,
    Shadow,
    Power,
    Cursed,
    Formula,
    Heal,
    Runic,
    Vitality,
)
from domain.entities.weapon import (
    Tick,
    Fang,
    Fist,
    Hummer,
    Axe,
    Mace,
    Crossbow,
    Onion,
    Spear,
)
from domain.generation.dungeon import Dungeon
from domain.generation.map_generator import render_dungeon_map


class Level:
    """Полный игровой уровень — карта + все объекты.

    Генерирует dungeon, размещает игрока, монстров, предметы.

    Attributes:
        player (Player): главный герой
        monsters (list): враги уровня
        foods (list): еда
        elixirs (list): эликсиры
        scrolls (list): свитки
        weapons (list): оружие
        map (Map): карта с Tile
        entities (list): все объекты для рендера
    """

    def __init__(self):
        """Инициализирует пустой уровень."""

        self.player_name = None
        self.width = PLAYS_FIELD_WIDTH
        self.height = PLAYS_FIELD_HEIGHT
        self.dungeon = None
        self.player = None
        self.player_room = -1
        self.player_x = 0
        self.player_y = 0
        self.exit_x = 0
        self.exit_y = 0
        self.exit_room = -1
        self.level_num = 1
        self.monsters = []
        self.foods = []
        self.elixirs = []
        self.scrolls = []
        self.weapons = []
        self.entities = []
        self.map = None

    def generate_level(self):
        """Генерирует полный уровень: dungeon + объекты + герой."""

        self.dungeon = Dungeon(self.width, self.height)
        self.dungeon.create_full_dungeon()
        self.generate_player(self.player_name)
        self.generate_exit()
        self.generate_monsters_and_items()
        rendered_tiles = render_dungeon_map(
            self.width, self.height, self.dungeon, self.exit_x, self.exit_y
        )
        self.map = self._convert_to_domain_map(rendered_tiles)
        self.entities = (
            self.monsters + self.foods + self.elixirs + self.scrolls + self.weapons
        )

    @staticmethod
    def _convert_to_domain_map(rendered_tiles):
        """Конвертирует сырые клетки поля в доменные Tile/Map.

        Args:
            rendered_tiles: массив клеток от map_generator

        Returns:
            Map: доменная карта с Tile(walkable, transparent, kind)
        """

        tiles = []
        for y, row in enumerate(rendered_tiles):
            tiles_row = []
            for x, map_tile in enumerate(row):
                kind = map_tile.kind

                if kind in (FLOOR_TILE_CODE, CORRIDOR_TILE_CODE, STAIRS_TILE_CODE):
                    walkable = True
                    transparent = True
                elif kind == DOOR_TILE_CODE:
                    walkable = True
                    transparent = True
                else:
                    walkable = False
                    transparent = False

                tiles_row.append(Tile(walkable, transparent, kind))
            tiles.append(tiles_row)

        return Map(tiles)

    def generate_player(self, player_name):
        """Размещает героя в случайной комнате.

        Args:
            player_name (str): имя героя

        Returns:
            int: индекс комнаты героя
        """

        if not player_name:
            player_name = "Герой"
        for i in range(0, 100):
            self.log_to_file(f"{i}")
            self.player_room = random.randint(0, len(self.dungeon.all_rooms) - 1)
            room = self.dungeon.all_rooms[self.player_room]

            self.player_x = random.randint(room.x1 + 1, room.x2 - 2)
            self.player_y = random.randint(room.y1 + 1, room.y2 - 2)
            if self.dungeon.is_walkable(self.player_x, self.player_y):
                break
        self.player = Player(player_name, self.player_x, self.player_y)
        self.player.start_game()

        return self.player_room

    def generate_exit(self):
        """Размещает лестницу на другой уровень в случайной комнате."""

        available_rooms = [
            i for i in range(len(self.dungeon.all_rooms)) if i != self.player_room
        ]
        self.exit_room = random.choice(available_rooms)
        room = self.dungeon.all_rooms[self.exit_room]

        attempts = 0
        while attempts < 100:
            left = room.x1 + 3
            top = room.y1 + 3
            right = room.x2 - 3
            bottom = room.y2 - 3

            if left <= right and top <= bottom:
                self.exit_x = random.randint(left, right)
                self.exit_y = random.randint(top, bottom)
                if (self.exit_x, self.exit_y) != (self.player_x, self.player_y):
                    return
            else:
                self.exit_room = random.choice(available_rooms)
                room = self.dungeon.all_rooms[self.exit_room]
            attempts += 1

    @staticmethod
    def create_random_object(x, y, object_type):
        """Создает случайный объект указанного типа.

        Args:
            x (int): координата X
            y (int): координата Y
            object_type (str): monster/food/elixir/scroll/weapon

        Returns:
            GameObject: случайный экземпляр класса
        """

        type_lists = {
            "monster": [Zombie, Vampire, Ghost, Ogre, Snake, Mimic],
            "food": [Ration, Bread, Jelly, Porridge, Fruit],
            "elixir": [Rapid, Rat, Spider, Berserk, Fire, Troll, Live, Blood, Bone],
            "scroll": [
                Wind,
                Acrobat,
                Shadow,
                Power,
                Cursed,
                Formula,
                Heal,
                Runic,
                Vitality,
            ],
            "weapon": [Tick, Fang, Fist, Hummer, Axe, Mace, Crossbow, Onion, Spear],
        }

        object_list = type_lists.get(object_type, [])

        object_class = random.choice(object_list)
        return object_class(x, y)

    def generate_objects(self, objects, max_objects_per_level, object_type):
        """Размещает объекты по комнатам с учетом сложности уровня.

        Args:
            objects (list): список для заполнения объектами
            max_objects_per_level (int): максимум объектов на уровне
            object_type (str): тип объектов (monster/food/...)
        """

        occupied_positions = set()

        occupied_positions.add((self.player_x, self.player_y))
        occupied_positions.add((self.exit_x, self.exit_y))

        for obj_list in [
            self.monsters,
            self.foods,
            self.elixirs,
            self.scrolls,
            self.weapons,
        ]:
            for obj in obj_list:
                occupied_positions.add((obj.x, obj.y))

        max_objects = max_objects_per_level + self.level_num // LEVEL_UPDATE_DIFFICULTY

        enemy_rooms = []
        for i, room in enumerate(self.dungeon.all_rooms):
            if object_type == "monster" and i != self.player_room:
                enemy_rooms.append(room)
            elif object_type != "monster":
                enemy_rooms.append(room)

        total_enemy_rooms = len(enemy_rooms)

        if total_enemy_rooms != 0:
            objects_per_room = max_objects // total_enemy_rooms
            extra_objects = max_objects % total_enemy_rooms

            for room_index, room in enumerate(enemy_rooms):
                count_objects = objects_per_room
                if room_index < extra_objects:
                    count_objects += 1

                count_objects = random.randint(0, count_objects)

                for _ in range(count_objects):
                    attempts = 0
                    while attempts < 50:
                        x = random.randint(room.x1 + 1, room.x2 - 2)
                        y = random.randint(room.y1 + 1, room.y2 - 2)

                        position = (x, y)

                        if (
                            position not in occupied_positions
                            and (x, y) != (self.player_x, self.player_y)
                            and (x, y) != (self.exit_x, self.exit_y)
                        ):

                            obj = self.create_random_object(x, y, object_type)
                            obj.create()
                            objects.append(obj)

                            occupied_positions.add(position)
                            break
                        attempts += 1
                        if self.dungeon.is_walkable(x, y):
                            break
                    else:
                        continue

    def generate_monsters_and_items(self):
        """Генерирует всех монстров и предметы уровня."""

        self.generate_objects(self.monsters, MAX_MONSTERS_PER_LEVEL, "monster")
        self.generate_objects(self.foods, MAX_ITEMS_PER_LEVEL, "food")
        self.generate_objects(self.elixirs, MAX_ITEMS_PER_LEVEL, "elixir")
        self.generate_objects(self.scrolls, MAX_ITEMS_PER_LEVEL, "scroll")
        self.generate_objects(self.weapons, MAX_ITEMS_PER_LEVEL, "weapon")

    # TODO БАЗА Добавить генерацию выхода вместо лестницы, если уровень 21

    def generate_victory_level(self, player):
        """Создаёт уровень победы - пустая карта с игроком в центре."""

        victory_level = Level()
        victory_level.width = 20
        victory_level.height = 20
        victory_level.player = player
        victory_level.monsters = []
        victory_level.foods = []
        victory_level.elixirs = []
        victory_level.scrolls = []
        victory_level.weapons = []
        victory_level.entities = []

        # Создаём пустую карту
        tiles = []
        for y in range(victory_level.height):
            row = []
            for x in range(victory_level.width):
                kind = FLOOR_TILE_CODE
                walkable = True
                transparent = True
                row.append(Tile(walkable, transparent, kind))
            tiles.append(row)

        victory_level.map = Map(tiles)

        # Размещаем игрока в центре
        player.x = victory_level.width // 2
        player.y = victory_level.height // 2
        victory_level.player_x = player.x
        victory_level.player_y = player.y

        return victory_level

    def log_to_file(self, message: str, filename: str = "log_level.txt") -> None:
        """ "Функция логирования для отладки"""
        with open(filename, "a", encoding="utf-8") as f:
            f.write(message + "\n")

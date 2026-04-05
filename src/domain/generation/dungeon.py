import math
import random

from config import (
    ROOMS_IN_HEIGHT,
    ROOMS_IN_WIDTH,
    MIN_ROOM_WIDTH,
    MAX_ROOM_WIDTH,
    MIN_ROOM_HEIGHT,
    MAX_ROOM_HEIGHT,
    CELL_WIDTH,
    CELL_HEIGHT,
    CORRIDOR_SIZE,
)
from domain.entities.room import Room


class Dungeon:
    """Генератор подземелья с комнатно-коридорной архитектурой.

    Создает сетку комнат заданного размера, соединяет их коридорами по алгоритму Краскала (минимальное островное дерево MST).

    Attributes:
        width (int): ширина всей карты в клетках.
        height (int): высота всей карты в клетках.
        rooms (list[list[Room]]): двумерная сетка комнат (ROOMS_IN_HEIGHT х ROOMS_IN_WIDTH).
        all_rooms (list[Room]): плоский список всех комнат.
        room_edges (list[tuple]): ребра для MST (first_room, second_room, distance).
        corridors (list[tuple]): координаты и размеры коридоров (x, y, width, height).
        doors (list[tuple]): позиции дверей (x, y).
    """

    def __init__(self, width, height):
        """Инициализирует пустое подземелье заданных размеров.
        Args:
            width (int): ширина всей карты в клетках.
            height (int): высота всей карты в клетках.
        """
        self.width = width
        self.height = height
        self.rooms = []
        for row in range(ROOMS_IN_HEIGHT):
            new_row = []
            for col in range(ROOMS_IN_WIDTH):
                new_row.append(None)
            self.rooms.append(new_row)
        self.all_rooms = []
        self.room_edges = []
        self.corridors = []
        self.doors = []

    def generate_rooms(self):
        """Генерирует случайные комнаты в сетке ROOMS_IN_HEIGHT х ROOMS_IN_WIDTH.

        Каждая комната размещается в своей ячейке сетки со случайными отступами и случайными размерами.
        """
        for row in range(ROOMS_IN_HEIGHT):
            for col in range(ROOMS_IN_WIDTH):
                width_room = random.randint(MIN_ROOM_WIDTH, MAX_ROOM_WIDTH)
                height_room = random.randint(MIN_ROOM_HEIGHT, MAX_ROOM_HEIGHT)

                x_offset = random.randint(2, CELL_WIDTH - width_room)
                y_offset = random.randint(1, CELL_HEIGHT - height_room)

                x = col * CELL_WIDTH + x_offset
                y = row * CELL_HEIGHT + y_offset

                room = Room(x, y, width_room, height_room)
                self.rooms[row][col] = room
                self.all_rooms.append(room)

    @staticmethod
    def calculate_distance(first_room, second_room):
        """Вычисляет евклидово расстояние между центрами двух комнат.

        Args:
            first_room (Room): первая комната.
            second_room (Room): вторая комната.

        Returns:
            float: расстояние между центрами соседних комнат.
        """
        dx = second_room.center_x - first_room.center_x
        dy = second_room.center_y - first_room.center_y
        return math.sqrt(dx * dx + dy * dy)

    def generate_room_edges(self):
        """Создает граф связности между соседними комнатами.

        Добавляет ребра только между соседями справа и снизу для избежания дублирования.
        """
        for row in range(ROOMS_IN_HEIGHT):
            for col in range(ROOMS_IN_WIDTH):
                room_index = row * ROOMS_IN_WIDTH + col
                room = self.rooms[row][col]

                if col + 1 < ROOMS_IN_WIDTH:
                    right_room = self.rooms[row][col + 1]
                    dist = self.calculate_distance(room, right_room)
                    self.room_edges.append((room_index, room_index + 1, dist))

                if row + 1 < ROOMS_IN_HEIGHT:
                    down_room = self.rooms[row + 1][col]
                    dist = self.calculate_distance(room, down_room)
                    self.room_edges.append(
                        (room_index, room_index + ROOMS_IN_WIDTH, dist)
                    )

    @staticmethod
    def calculate_width_corridor_part(first, second):
        """Вычисляет длину прямого участка коридора.

        Args:
            first (int): начальная координата.
            second (int): конечная координата.

        Returns:
            int: длина прямого участка.
        """
        return abs(second - first) + 1

    def generate_horizontal_corridors(self, first_index, second_index):
        """Создает L-образный горизонтальный коридор между двумя комнатами.

        Соединяет случайные точки на правой стене первой комнаты и левой стене второй комнаты.

        Args:
            first_index (int): индекс первой комнаты в all_rooms.
            second_index (int): индекс второй комнаты в all_rooms.
        """
        first_room = self.all_rooms[first_index]
        second_room = self.all_rooms[second_index]

        first_x = first_room.x2 - 1
        first_y = random.randint(first_room.y1 + 1, first_room.y2 - 2)
        second_x = second_room.x1
        second_y = random.randint(second_room.y1 + 1, second_room.y2 - 2)

        self.doors.append((first_x, first_y))
        self.doors.append((second_x, second_y))

        if second_y == first_y:
            self.corridors.append(
                (
                    first_x,
                    first_y,
                    self.calculate_width_corridor_part(first_x, second_x),
                    CORRIDOR_SIZE,
                )
            )
        else:
            vertical_x = random.randint(first_x + 1, second_x - 1)
            self.corridors.append(
                (
                    first_x,
                    first_y,
                    self.calculate_width_corridor_part(first_x, vertical_x),
                    CORRIDOR_SIZE,
                )
            )
            self.corridors.append(
                (
                    vertical_x,
                    min(first_y, second_y),
                    CORRIDOR_SIZE,
                    self.calculate_width_corridor_part(first_y, second_y),
                )
            )
            self.corridors.append(
                (
                    vertical_x,
                    second_y,
                    self.calculate_width_corridor_part(vertical_x, second_x),
                    CORRIDOR_SIZE,
                )
            )

    def generate_vertical_corridors(self, first_index, second_index):
        """Создает L-образный вертикальный коридор между двумя комнатами.

        Соединяет случайные точки на нижней стене первой комнаты и верхней стене второй комнаты.

        Args:
            first_index (int): индекс первой комнаты в all_rooms.
            second_index (int): индекс второй комнаты в all_rooms.
        """

        first_room = self.all_rooms[first_index]
        second_room = self.all_rooms[second_index]

        first_x = random.randint(first_room.x1 + 1, first_room.x2 - 2)
        first_y = first_room.y2 - 1
        second_x = random.randint(second_room.x1 + 1, second_room.x2 - 2)
        second_y = second_room.y1

        self.doors.append((first_x, first_y))
        self.doors.append((second_x, second_y))

        if second_x == first_x:
            self.corridors.append(
                (
                    first_x,
                    first_y,
                    CORRIDOR_SIZE,
                    self.calculate_width_corridor_part(first_y, second_y),
                )
            )
        else:
            horizontal_y = random.randint(first_y + 1, second_y - 1)
            self.corridors.append(
                (
                    first_x,
                    first_y,
                    CORRIDOR_SIZE,
                    self.calculate_width_corridor_part(first_y, horizontal_y),
                )
            )
            self.corridors.append(
                (
                    min(first_x, second_x),
                    horizontal_y,
                    self.calculate_width_corridor_part(first_x, second_x),
                    CORRIDOR_SIZE,
                )
            )
            self.corridors.append(
                (
                    second_x,
                    horizontal_y,
                    CORRIDOR_SIZE,
                    self.calculate_width_corridor_part(horizontal_y, second_y),
                )
            )

    def generate_all_corridors(self):
        """Соединяет все комнаты коридорами по алгоритму Краскала (MST).

        Использует Union-Find для создания минимального связанного подграфа без циклов.
        """
        random.shuffle(self.room_edges)

        parent = list(range(len(self.all_rooms)))
        rank = [0] * len(self.all_rooms)

        def find_set(x):
            if parent[x] != x:
                parent[x] = find_set(parent[x])
            return parent[x]

        def union_sets(x, y):
            is_union = False
            px, py = find_set(x), find_set(y)
            if px != py:
                if rank[px] < rank[py]:
                    parent[px] = py
                elif rank[px] > rank[py]:
                    parent[py] = px
                else:
                    parent[py] = px
                    rank[px] += 1
                is_union = True
            return is_union

        for edge in self.room_edges:
            first_index = edge[0]
            second_index = edge[1]

            if find_set(first_index) != find_set(second_index):
                union_sets(first_index, second_index)
                if second_index == first_index + 1:
                    self.generate_horizontal_corridors(first_index, second_index)
                else:
                    self.generate_vertical_corridors(first_index, second_index)

    def create_full_dungeon(self):
        """Создает полное подземелье (комнаты и коридоры)."""
        self.generate_rooms()
        self.generate_room_edges()
        self.generate_all_corridors()

    def is_walkable(self, x: int, y: int) -> bool:
        """Проверяет, является ли точка (x, y) проходимой (комната или коридор)."""

        # Проверка точка внутри любой комнаты
        for room in self.all_rooms:
            if room.x1 <= x < room.x2 and room.y1 <= y < room.y2:
                return True

        # Проверка точка внутри любого коридора
        for cx, cy, cw, ch in self.corridors:
            if cx <= x < cx + cw and cy <= y < cy + ch:
                return True

        return False

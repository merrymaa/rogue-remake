from dataclasses import dataclass


@dataclass
class Room:
    """Комната подземелья для генерации dungeon.

    Используется Dungeon для размещения комнат.

    Attributes:
        x1 (int): левый верхний угол X
        y1 (int): левый верхний угол Y
        x2 (int): правый нижний угол X
        y2 (int): правый нижний угол Y
        center_x (int): центральная координата X
        center_y (int): центральная координата Y
    """

    def __init__(self, x, y, width, height):
        """Инициализирует комнату по координатам и размерам.

        Args:
            x (int): левый верхний угол X
            y (int): левый верхний угол Y
            width (int): ширина комнаты
            height (int): высота комнаты
        """

        self.x1 = x
        self.y1 = y
        self.x2 = x + width
        self.y2 = y + height
        self.center_x = (self.x1 + self.x2) // 2
        self.center_y = (self.y1 + self.y2) // 2

from domain.entities.elixir import Elixir
from domain.entities.food import Food
from domain.entities.item import Treasure
from domain.entities.scroll import Scroll
from domain.entities.weapon import Weapon


class Backpack:
    """Рюкзак игрока.

    Хранит в себе все типы предметов. Поддерживает использование предметов.

    Attributes:
        MAX_CAPACITY (int): максимальное количество предметов каждого типа (9).

    """

    MAX_CAPACITY = 9

    def __init__(self):
        """Инициализирует пустой рюкзак."""

        self.items = {
            "treasure": [],
            "food": [],
            "scroll": [],
            "elixir": [],
            "weapon": [],
        }

    @staticmethod
    def get_item_type(item: object):
        """Определяет тип предмета по его классу.

        Args:
            item: экземпляр предмета.

        Returns:
            str | None: тип предмета ("treasure", "food" и т.д.) или None.
        """

        item_type = None
        if isinstance(item, Treasure):
            item_type = "treasure"
        elif isinstance(item, Food):
            item_type = "food"
        elif isinstance(item, Elixir):
            item_type = "elixir"
        elif isinstance(item, Scroll):
            item_type = "scroll"
        elif isinstance(item, Weapon):
            item_type = "weapon"
        return item_type

    def add_item(self, item: object):
        """Добавляет предмет в рюкзак.

        Args:
            item (object): предмет для добавления (food, elixir, scroll, weapon).
        Returns:
            bool: True если добавлен успешно, False если слот полон.
        """

        is_added = False
        item_type = self.get_item_type(item)
        if item_type and len(self.items[item_type]) < self.MAX_CAPACITY:
            self.items[item_type].append(item)
            is_added = True
        return is_added

    def del_item(self, item_type: str, index: int):
        """Удаляет предмет из рюкзака после использования.

        Args:
            item_type (str): тип предмета.
            index (int): порядковый номер предмета.
        Returns:
            bool: True если удален успешно, False если индекс неверный.
        """

        if item_type in self.items and 0 <= index < len(self.items[item_type]):
            self.items[item_type].pop(index)
            return True
        return False

    def show_inventory_menu(self, item_type: str):
        """Возвращает строки меню для выбора предметов заданного типа.

        Args:
            item_type (str): тип предметов ('food', 'weapon' и т.д.)

        Returns:
            list[str]: список строк для отображения меню.
        """

        items = self.items.get(item_type, [])
        max_slots = 10 if item_type == "weapon" else 9

        menu_lines = [f"=== {item_type.upper()} ==="]

        if item_type == "weapon":
            menu_lines.append("0 - Убрать текущее в рюкзак")

        for i in range(max_slots):
            if i < len(items):
                item_name = getattr(items[i], "name", items[i].kind)
                menu_lines.append(f"  {i + 1}. {item_name}")
            else:
                menu_lines.append(f"  {i + 1}. Пусто")

        return menu_lines

    def select_item(self, item_type: str, index: int):
        """Возвращает предмет по индексу или None.

        Args:
            item_type (str): тип предмета.
            index (int): индекс предмета в списке.

        Returns:
            object | None: предмет или None если индекс неверный.
        """

        if item_type in self.items and 0 <= index < len(self.items[item_type]):
            return self.items[item_type][index]
        return None

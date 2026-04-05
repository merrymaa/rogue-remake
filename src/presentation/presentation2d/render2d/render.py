import curses

from .colors import COLORS
from .entities.enemies import ENEMIES
from .entities.items import ITEMS
from .entities.player import PLAYER
from .tiles import TILES


class Render2d:
    """Класс отрисовки текущего WorldView на экране curses (без мерцания)."""

    def __init__(self):
        self.color_pairs = {}

    def init_colors(self, stdscr):
        curses.start_color()
        curses.use_default_colors()

        max_pairs = curses.COLOR_PAIRS
        color_list = list(COLORS.items())

        for i, (color_name, (fg, bg)) in enumerate(
            color_list[: max_pairs - 1], start=1
        ):
            if isinstance(fg, int) and fg & curses.A_DIM:
                curses.init_pair(i, fg & ~curses.A_DIM, bg)
            else:
                curses.init_pair(i, fg, bg)
            self.color_pairs[color_name] = i

    def color_id(self, color_name):
        """Вернуть id цветовой пары по имени (0 если нет)."""
        return self.color_pairs.get(color_name, 0)

    def draw_world(self, stdscr, world_view):
        """Рисует состояние мира во внутреннем буфере и показывает его за один кадр."""

        height = len(world_view.tiles)
        width = len(world_view.tiles[0]) if height else 0

        pad_h = height + 5
        pad_w = width + 10
        buffer = curses.newpad(pad_h, pad_w)

        for y, row in enumerate(world_view.tiles):
            for x, tile_view in enumerate(row):

                if not tile_view.explored:
                    buffer.addch(y, x, " ")
                    continue

                try:
                    tile_render = TILES[tile_view.kind]
                    symbol = tile_render.symbol
                    color_id = self.color_id(tile_render.color)

                    attr = curses.color_pair(color_id)

                    if not tile_view.visible:
                        attr |= curses.A_DIM

                    buffer.addch(y, x, symbol, attr)
                except (KeyError, curses.error):
                    pass

        for ent in world_view.entities:
            try:
                if ent.kind in PLAYER:
                    data = PLAYER[ent.kind]
                elif ent.kind in ENEMIES:
                    data = ENEMIES[ent.kind]
                elif ent.kind in ITEMS:
                    data = ITEMS[ent.kind]
                else:
                    continue

                symbol = data.symbol
                color_id = self.color_id(data.color)
                buffer.addch(ent.y, ent.x, ord(symbol), curses.color_pair(color_id))
            except (KeyError, curses.error):
                pass

        hud = world_view.hud
        hud_y = height + 1
        hud_line = f"HP:{hud.hp:3}/{hud.hp_max:3}  Dex:{hud.dexterity:2}  Str:{hud.strength:2}  Lvl:{hud.level:2}  Treasure:{hud.treasure:3}  Weapon:{hud.weapon}"
        if hasattr(hud, "buffs") and hud.buffs:
            hud_line += f"  [{hud.buffs}]"
        buffer.addstr(hud_y, 0, hud_line, curses.A_BOLD)

        if world_view.message:
            msg_y = hud_y + 1
            buffer.addstr(msg_y, 0, world_view.message[: width - 1])

        max_y, max_x = curses.LINES - 1, curses.COLS - 1
        buffer.refresh(0, 0, 0, 0, min(max_y, pad_h - 1), min(max_x, pad_w - 1))

        h, w = stdscr.getmaxyx()
        msg_start_y = h - 12

        for i in range(12):
            stdscr.move(msg_start_y + i, 0)
            stdscr.clrtoeol()
        if hasattr(world_view, "menu_lines") and world_view.menu_lines:
            for i, line in enumerate(world_view.menu_lines[:10]):
                y = msg_start_y + i
                if y < h - 1:
                    safe_line = line[: w - 5]
                    stdscr.addstr(y, 1, safe_line, curses.A_BOLD)
        stdscr.refresh()

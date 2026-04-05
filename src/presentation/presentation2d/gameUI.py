import curses
from time import sleep
from .constants import *
from .controller2d.controller2d import Controller2d
from .render2d.render import Render2d
from config import *
from datalayer import save_manager
from datalayer.save_manager import add_record, load_game_data


class GameUI:
    """Presentation‑слой: управляет отрисовкой и вводом с помощью curses"""

    def __init__(self, world):
        self.world = world
        self.renderer = Render2d()
        self.controller = Controller2d()
        self.h = PLAYS_FIELD_HEIGHT
        self.w = PLAYS_FIELD_WIDTH

    def run(self):
        """Запускает curses‑сессию и главный игровой цикл"""
        curses.wrapper(self.loop)

    def draw_menu(self, stdscr, menu_items, title=None, subtitle=None):
        current_idx = 0
        h, w = stdscr.getmaxyx()

        while True:
            stdscr.clear()

            if title:
                title_y = max(1, h // 3)
                title_x = max(0, (w - len(title)) // 2)
                stdscr.addstr(title_y, title_x, title, curses.A_BOLD)

            if subtitle and title:
                subtitle_y = max(3, title_y + 2)
                subtitle_x = max(0, (w - len(subtitle)) // 2)
                stdscr.addstr(subtitle_y, subtitle_x, subtitle)

            base_y = h // 2 - len(menu_items) // 6
            if title:
                base_y += 2

            for i, item in enumerate(menu_items):
                x = (w - len(item)) // 2
                y = base_y + i
                if i == current_idx:
                    stdscr.attron(curses.A_REVERSE)
                    stdscr.addstr(y, x, item)
                    stdscr.attroff(curses.A_REVERSE)
                else:
                    stdscr.addstr(y, x, item)

            stdscr.refresh()
            key = stdscr.get_wch()

            if key in (curses.KEY_UP, "w", "W"):
                current_idx = (current_idx - 1) % len(menu_items)
            elif key in (curses.KEY_DOWN, "s", "S"):
                current_idx = (current_idx + 1) % len(menu_items)
            elif key in ("\n", " ", curses.KEY_ENTER):  # Enter или Пробел
                return menu_items[current_idx]
            elif key in ("q", "Q", "\x1b", 27):  # Esc или Q — выход/назад
                return None

    def show_info_screen(self, stdscr, text_title, text_content=None):
        """Показывает экран с информацией и ждет нажатия ESC для возврата."""
        h, w = stdscr.getmaxyx()
        while True:
            stdscr.clear()
            stdscr.addstr(h // 2 - 2, (w - len(text_title)) // 2, text_title, curses.A_BOLD)

            if text_content:
                stdscr.addstr(h // 2, (w - len(text_content)) // 2, text_content)

            msg = PRESS_ESC
            stdscr.addstr(h - 2, (w - len(msg)) // 2, msg, curses.A_DIM)

            stdscr.refresh()

            key = stdscr.get_wch()
            if key in ("\x1b", 27, "q", "Q"):  # ESC
                break

    def save_stat(self):
        self.world.statistics["current_level"] = self.world.num_of_level
        self.world.statistics["treasure_count"] = self.world.treasure
        add_record(self.world.level.player_name, self.world.statistics)

    def show_intro(self, stdscr):
        """Отображает основное меню с пунктами и обработкой выбора."""
        curses.curs_set(0)
        h, w = stdscr.getmaxyx()
        self.h = h
        self.w = w

        while True:
            selected_option = self.draw_menu(stdscr, MENU_ITEMS, TITLE, SUBTITLE)
            if selected_option == "Новая игра":
                self.show_name_input(stdscr)
                if self.world.running:
                    break

            elif selected_option == "Загрузить игру":
                save_file = self.load_game_menu(stdscr)
                if save_file:
                    success = self.world.load_game(save_file)

                    if success:
                        self.world.running = True
                        break
                    else:
                        self.show_info_screen(stdscr, "Ошибка загрузки сохранения", PRESS_ESC)


            elif selected_option == "Рекордсмены":

                raw_data = save_manager.top_10_players()
                if not raw_data:
                    self.show_info_screen(stdscr, "Рекорды", "Пока нет рекордов.")

                display_list = []
                if raw_data:
                    header = (
                        f"{'ИМЯ':<8} | {'Сокр':^4} | {'Ур':^2} | {'Враг':^4} | "
                        f"{'Еда':^3} | {'Элик':^4} | {'Свит':^4} | "
                        f"{'Атк':^4} | {'Ран':^4} | {'Ход':^5}"
                    )
                    display_list.append(header)
                    display_list.append("-" * len(header))

                    for rec in raw_data:
                        name = (rec.get('name') or 'player')[:8]
                        st = rec.get('statistic', {})

                        # Формируем строку данных
                        line = (
                            f"{name:<8} | "
                            f"{st.get('treasure_count', 0):^4} | "
                            f"{st.get('current_level', 0):^2} | "
                            f"{st.get('defeated_enemies', 0):^4} | "
                            f"{st.get('food_consumed', 0):^3} | "
                            f"{st.get('elixirs_drunk', 0):^4} | "
                            f"{st.get('scrolls_read', 0):^4} | "
                            f"{st.get('hits_dealt', 0):^4} | "
                            f"{st.get('hits_received', 0):^4} | "
                            f"{st.get('cells_moved', 0):^5}"
                        )
                        display_list.append(line)

                    self.draw_menu(stdscr, display_list, title="ТОП 10 - ИГРОКОВ", subtitle=PRESS_ESC)


            elif selected_option == "Выход" or selected_option is None:
                self.world.running = False
                break

        stdscr.clear()

    def load_game_menu(self, stdscr):
        saves = save_manager.scan_folder_basic()

        if not saves:
            self.show_info_screen(stdscr, "Сохранения", "Нет доступных сохранений.")
            return None

        selected_file = self.draw_menu(stdscr, saves, title="Загрузить игру", subtitle=PRESS_ESC)

        return selected_file

    def show_name_input(self, stdscr):
        """Диалог ввода имени героя (с поддержкой кириллицы)."""
        stdscr.clear()
        curses.curs_set(1)
        h, w = stdscr.getmaxyx()

        stdscr.addstr(h // 2 - 2, (w - 26) // 2, INPUT_NAME)
        stdscr.refresh()

        hero_name = ""
        name_y = h // 2
        name_x = (w - 20) // 2
        stdscr.move(name_y, name_x)

        while True:
            key = stdscr.get_wch()
            if key in ("\n", "\r", curses.KEY_ENTER):
                hero_name = hero_name.strip()
                if hero_name:
                    break
            elif key in ("\b", "\x7f", curses.KEY_BACKSPACE):
                if hero_name:
                    hero_name = hero_name[:-1]
                    stdscr.addstr(name_y, name_x, " " * 20)
                    stdscr.addstr(name_y, name_x, hero_name)
                    stdscr.move(name_y, name_x + len(hero_name))
            elif isinstance(key, str) and len(key) == 1 and len(hero_name) < 18:
                hero_name += key
                stdscr.addstr(name_y, name_x, hero_name)
                stdscr.move(name_y, name_x + len(hero_name))
            elif key in ("q", "Q", "\x1b", 27):  # Esc для отмены ввода
                hero_name = ""
                break

        curses.curs_set(0)
        stdscr.clear()

        if hero_name:
            self.world.new_game()
            self.world.level.player_name = hero_name

    def loop(self, stdscr):
        curses.curs_set(0)
        self.renderer.init_colors(stdscr)
        stdscr.nodelay(False)
        stdscr.keypad(True)

        while True:

            self.show_intro(stdscr)

            if not self.world.running:
                break

            while self.world.running:

                command = self.controller.handle_input(stdscr)
                if command:
                    self.world.handle_command(command)

                if self.world.game_win:
                    self.show_game_win(stdscr)
                    break

                if self.world.player.health <= 0:
                    self.show_game_over(stdscr)
                    break

                if command == "quit":
                    selected_option = self.draw_menu(stdscr, ['Да', 'Нет'], DO_YOU_WANT_SAVE_GAME)
                    if selected_option == "Да":
                        self.world.save_game()
                        self.save_stat()
                        break
                    if selected_option == "Нет":
                        self.save_stat()
                        break

                world_view = self.world.to_view()
                self.renderer.draw_world(stdscr, world_view)

        stdscr.clear()
        stdscr.addstr(
            self.h // 2,
            self.w // 2 - len(QUIT_MESSAGE) // 2,
            QUIT_MESSAGE,
            curses.A_BOLD,
        )

        stdscr.refresh()
        stdscr.getch()

    def show_game_over(self, stdscr):
        """Показывает экран Game Over"""
        stdscr.clear()
        h, w = stdscr.getmaxyx()

        stdscr.border()

        # Сообщение о проигрыше
        game_over_msg = GAME_OVER_MESSAGE
        msg_x = w // 2 - len(game_over_msg) // 2
        msg_y = h // 2 - 2
        stdscr.addstr(msg_y, msg_x, game_over_msg, curses.A_BOLD)
        self.save_stat()

        continue_msg = PRESS_ANY_KEY
        continue_x = w // 2 - len(continue_msg) // 2
        stdscr.addstr(msg_y + 2, continue_x, continue_msg)

        stdscr.refresh()
        stdscr.getch()

    def show_game_win(self, stdscr):
        """"Показывает экран Победы"""
        stdscr.clear()
        h, w = stdscr.getmaxyx()

        stdscr.border()

        # Сообщение о проигрыше
        game_over_msg = GAME_WIN
        msg_x = w // 2 - len(game_over_msg) // 2
        msg_y = h // 2 - 2
        stdscr.addstr(msg_y, msg_x, game_over_msg, curses.A_BOLD)
        self.save_stat()

        continue_msg = PRESS_ANY_KEY
        continue_x = w // 2 - len(continue_msg) // 2
        stdscr.addstr(msg_y + 2, continue_x, continue_msg)

        stdscr.refresh()
        stdscr.getch()

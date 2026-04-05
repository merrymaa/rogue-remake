from domain.classgame import Game
from presentation.presentation2d.gameUI import GameUI
import time


def main():
    game = Game()
    game.new_game()
    ui = GameUI(game)

    ui.run()


if __name__ == "__main__":
    main()

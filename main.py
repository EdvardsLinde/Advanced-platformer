"""
Advanced Platformer – entry point.

Run:
    python main.py
"""

import sys
import pygame
from game import Game


def main() -> None:
    pygame.init()
    game = Game()
    game.run()


if __name__ == "__main__":
    main()

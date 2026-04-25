"""
Level definitions.

Each _levelN() function returns:
    (platforms, enemies, coins, goal, spawn_x, spawn_y)

Level 1 – gentle introduction, wide platforms, slow enemies.
Level 2 – moderate gaps and faster enemies.
Level 3 – tight island-hopping with fast enemies.
"""

from entities import Platform, Enemy, Coin, Goal
from settings import *

GY = SCREEN_H - 40   # y-coordinate of ground surface


def load_level(n: int) -> tuple:
    if n == 1:
        return _level1()
    if n == 2:
        return _level2()
    if n == 3:
        return _level3()
    raise ValueError(f"Level {n} does not exist.")


# ── Level 1 ────────────────────────────────────────────────────────────────

def _level1() -> tuple:
    plats = [
        # Ground (two small gaps to cross)
        Platform(  0, GY, 620, 40),
        Platform(670, GY, 520, 40),
        Platform(1260, GY, 440, 40),
        Platform(1780, GY, 560, 40),
        Platform(2420, GY, 380, 40),
        # Floating steps
        Platform( 180, GY - 110, 120, 20),
        Platform( 360, GY - 190, 120, 20),
        Platform( 560, GY - 260, 150, 20),
        Platform( 760, GY - 190, 140, 20),
        Platform( 960, GY - 130, 160, 20),
        Platform(1170, GY - 210, 180, 20),
        Platform(1410, GY - 150, 160, 20),
        Platform(1640, GY - 230, 140, 20),
        Platform(1870, GY - 170, 180, 20),
        Platform(2100, GY - 250, 200, 20),
        Platform(2360, GY - 170, 160, 20),
    ]
    enemies = [
        Enemy( 200, GY - EN_H,         0,  600),
        Enemy( 720, GY - EN_H,       670, 1160),
        Enemy(1290, GY - EN_H,      1260, 1700),
        Enemy(1820, GY - EN_H,      1780, 2320),
        Enemy(1170 + 20, GY - 210 - EN_H, 1170, 1350),   # elevated guard
    ]
    coins = [
        Coin( 240, GY - 140), Coin( 420, GY - 220), Coin( 620, GY - 290),
        Coin( 830, GY - 220), Coin(1020, GY - 160), Coin(1260, GY - 240),
        Coin(1490, GY - 180), Coin(1720, GY - 260), Coin(1950, GY - 200),
        Coin(2200, GY - 280), Coin( 320, GY -  50), Coin( 920, GY -  50),
        Coin(1530, GY -  50), Coin(2050, GY -  50), Coin(2440, GY - 200),
    ]
    goal = Goal(2640, GY)
    return plats, enemies, coins, goal, 60, GY - PL_H


# ── Level 2 ────────────────────────────────────────────────────────────────

def _level2() -> tuple:
    plats = [
        # Sparse ground – crossing gaps is mandatory
        Platform(   0, GY, 300, 40),
        Platform( 380, GY, 200, 40),
        Platform( 660, GY, 180, 40),
        Platform(1000, GY, 300, 40),
        Platform(1400, GY, 200, 40),
        Platform(1750, GY, 300, 40),
        Platform(2200, GY, 600, 40),
        # Tight stepping stones
        Platform( 140, GY - 130, 100, 20),
        Platform( 310, GY - 210, 100, 20),
        Platform( 470, GY - 290, 120, 20),
        Platform( 650, GY - 170, 120, 20),
        Platform( 820, GY - 250, 100, 20),
        Platform( 990, GY - 330, 120, 20),
        Platform(1160, GY - 250, 100, 20),
        Platform(1340, GY - 170, 130, 20),
        Platform(1530, GY - 270, 100, 20),
        Platform(1700, GY - 190, 120, 20),
        Platform(1870, GY - 310, 140, 20),
        Platform(2070, GY - 230, 120, 20),
        Platform(2260, GY - 150, 160, 20),
    ]
    enemies = [
        Enemy( 100, GY - EN_H,         0,  270),
        Enemy( 420, GY - EN_H,       380,  560),
        Enemy( 700, GY - EN_H,       660,  820),
        Enemy(1050, GY - EN_H,      1000, 1280),
        Enemy(1820, GY - EN_H,      1750, 2020),
        Enemy( 470, GY - 290 - EN_H, 470,  580, speed=3),
        Enemy( 990, GY - 330 - EN_H, 990, 1100, speed=3),
    ]
    coins = [
        Coin( 190, GY - 160), Coin( 360, GY - 240), Coin( 530, GY - 320),
        Coin( 720, GY - 200), Coin( 880, GY - 280), Coin(1060, GY - 360),
        Coin(1230, GY - 280), Coin(1410, GY - 200), Coin(1590, GY - 300),
        Coin(1760, GY - 220), Coin(1950, GY - 340), Coin(2140, GY - 260),
        Coin(2340, GY - 180),
    ]
    goal = Goal(2700, GY)
    return plats, enemies, coins, goal, 60, GY - PL_H


# ── Level 3 ────────────────────────────────────────────────────────────────

def _level3() -> tuple:
    plats = [
        Platform(   0, GY, 200, 40),
        # Left island chain
        Platform( 280, GY -  90,  90, 20),
        Platform( 430, GY - 170,  90, 20),
        Platform( 580, GY - 250,  90, 20),
        Platform( 730, GY - 170,  90, 20),
        Platform( 880, GY -  90,  90, 20),
        Platform(1000, GY, 110, 40),
        # Central tower
        Platform(1160, GY - 130, 100, 20),
        Platform(1320, GY - 260, 100, 20),
        Platform(1480, GY - 390, 100, 20),
        Platform(1640, GY - 260, 100, 20),
        Platform(1800, GY - 130, 100, 20),
        Platform(1960, GY, 110, 40),
        # Right island chain
        Platform(2100, GY -  90,  90, 20),
        Platform(2250, GY - 170,  90, 20),
        Platform(2400, GY - 250,  90, 20),
        Platform(2560, GY - 170,  90, 20),
        Platform(2720, GY, 100, 40),
    ]
    enemies = [
        Enemy(  30, GY - EN_H,          0,  180, speed=3),
        Enemy( 290, GY -  90 - EN_H,  280,  360, speed=3),
        Enemy( 440, GY - 170 - EN_H,  430,  510, speed=3),
        Enemy( 590, GY - 250 - EN_H,  580,  660, speed=3),
        Enemy(1010, GY - EN_H,       1000, 1090, speed=4),
        Enemy(1170, GY - 130 - EN_H, 1160, 1250, speed=4),
        Enemy(1330, GY - 260 - EN_H, 1320, 1410, speed=4),
        Enemy(1490, GY - 390 - EN_H, 1480, 1570, speed=4),
        Enemy(2110, GY -  90 - EN_H, 2100, 2180, speed=3),
        Enemy(2260, GY - 170 - EN_H, 2250, 2330, speed=3),
    ]
    coins = [
        Coin( 330, GY - 130), Coin( 480, GY - 210), Coin( 630, GY - 290),
        Coin( 780, GY - 210), Coin( 930, GY - 130), Coin(1210, GY - 170),
        Coin(1370, GY - 300), Coin(1530, GY - 430), Coin(1690, GY - 300),
        Coin(2150, GY - 130), Coin(2300, GY - 210), Coin(2450, GY - 290),
        Coin(2610, GY - 210),
    ]
    goal = Goal(2780, GY)
    return plats, enemies, coins, goal, 60, GY - PL_H

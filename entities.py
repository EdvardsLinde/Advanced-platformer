"""
Platform, Enemy, Coin and Goal entities.

Each class owns its own update() and draw() logic so game.py stays clean.
"""

import pygame
import math
from settings import *


class Platform:
    def __init__(self, x: int, y: int, w: int, h: int,
                 color: tuple = BROWN) -> None:
        self.rect  = pygame.Rect(x, y, w, h)
        self.color = color

    def draw(self, surface: pygame.Surface, cam_x: int) -> None:
        rx = self.rect.x - cam_x
        if rx + self.rect.w < 0 or rx > SCREEN_W:
            return                              # skip off-screen tiles
        pygame.draw.rect(surface, self.color,
                         (rx, self.rect.y, self.rect.w, self.rect.h))
        if self.color == BROWN:
            pygame.draw.rect(surface, DARK_GREEN,
                             (rx, self.rect.y, self.rect.w, 8))


class Enemy:
    """
    Patrol enemy that walks between left_b and right_b.

    Decision point 5 – reverses direction when it hits a patrol boundary.
    """

    def __init__(self, x: int, y: int,
                 left_b: int, right_b: int, speed: int = 2) -> None:
        self.rect        = pygame.Rect(x, y, EN_W, EN_H)
        self.vel_x       = float(speed)
        self.left_b      = left_b
        self.right_b     = right_b
        self.anim_timer  = 0
        self.alive       = True

    def update(self) -> None:
        if not self.alive:
            return
        self.rect.x += int(self.vel_x)
        # Decision point 5 – boundary reversal
        if self.rect.right >= self.right_b:
            self.rect.right = self.right_b
            self.vel_x = -abs(self.vel_x)
        elif self.rect.left <= self.left_b:
            self.rect.left = self.left_b
            self.vel_x = abs(self.vel_x)
        self.anim_timer += 1

    def draw(self, surface: pygame.Surface, cam_x: int) -> None:
        if not self.alive:
            return
        dx = self.rect.x - cam_x
        dy = self.rect.y
        if dx + EN_W < 0 or dx > SCREEN_W:
            return

        facing = self.vel_x > 0

        # Shell body
        pygame.draw.rect(surface, RED,
                         (dx, dy, EN_W, EN_H), border_radius=6)
        pygame.draw.ellipse(surface, ORANGE,
                            (dx + 4, dy + 4, EN_W - 8, EN_H // 2 - 2))

        # Eyes
        ex  = dx + EN_W - 10 if facing else dx + 6
        ex2 = dx + EN_W - 20 if facing else dx + 16
        for eye_x in (ex, ex2):
            pygame.draw.circle(surface, WHITE, (eye_x, dy + 9), 5)
            pygame.draw.circle(surface, BLACK,
                               (eye_x + (1 if facing else -1), dy + 9), 2)

        # Angry brow
        bx = (dx + EN_W - 22, dx + EN_W - 6) if facing else (dx + 6, dx + 22)
        pygame.draw.line(surface, BLACK,
                         (bx[0], dy + 3), (bx[1], dy + 6), 2)

        # Animated legs
        lo = int(math.sin(self.anim_timer * 0.2) * 3)
        pygame.draw.rect(surface, DARK_GRAY,
                         (dx + 4,         dy + EN_H - 6, 8, 6 + lo))
        pygame.draw.rect(surface, DARK_GRAY,
                         (dx + EN_W - 12, dy + EN_H - 6, 8, 6 - lo))


class Coin:
    def __init__(self, x: int, y: int) -> None:
        self.x         = x
        self.y         = y
        self.rect      = pygame.Rect(x - COIN_R, y - COIN_R,
                                     COIN_R * 2, COIN_R * 2)
        self.collected = False
        self.timer     = 0

    def update(self) -> None:
        self.timer += 1

    def draw(self, surface: pygame.Surface, cam_x: int) -> None:
        if self.collected:
            return
        cx = self.x - cam_x
        if cx + COIN_R < 0 or cx - COIN_R > SCREEN_W:
            return
        cy = int(self.y + math.sin(self.timer * 0.07) * 4)
        pygame.draw.circle(surface, YELLOW, (int(cx), cy), COIN_R)
        pygame.draw.circle(surface, (200, 160, 0), (int(cx), cy), COIN_R, 2)
        pygame.draw.circle(surface, WHITE, (int(cx) - 2, cy - 3), 2)


class Goal:
    """Flag pole marking the end of a level."""

    def __init__(self, x: int, y: int) -> None:
        # Hitbox covers the lower half of the pole where the flag hangs
        self.rect  = pygame.Rect(x - 10, y - 80, 50, 82)
        self.x     = x
        self.y     = y
        self.timer = 0

    def update(self) -> None:
        self.timer += 1

    def draw(self, surface: pygame.Surface, cam_x: int) -> None:
        dx = self.x - cam_x
        dy = self.y
        if dx + 50 < 0 or dx - 10 > SCREEN_W:
            return

        # Pole
        pygame.draw.rect(surface, GRAY, (dx, dy - 90, 5, 92))

        # Waving flag
        wave = int(math.sin(self.timer * 0.1) * 6)
        pts  = [
            (dx + 5,  dy - 88),
            (dx + 38, dy - 76 + wave),
            (dx + 5,  dy - 64 + wave),
        ]
        pygame.draw.polygon(surface, GREEN, pts)
        pygame.draw.polygon(surface, DARK_GREEN, pts, 2)

        # Star on top
        self._star(surface, dx + 2, dy - 94, 7)

    @staticmethod
    def _star(surface: pygame.Surface, cx: int, cy: int, r: int) -> None:
        pts = []
        for i in range(10):
            angle  = math.pi / 2 + i * (2 * math.pi / 10)
            radius = r if i % 2 == 0 else r // 2
            pts.append((cx + math.cos(angle) * radius,
                        cy - math.sin(angle) * radius))
        pygame.draw.polygon(surface, YELLOW, pts)

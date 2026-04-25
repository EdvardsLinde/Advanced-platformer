import pygame
import math
from settings import *


class Player:
    """Player character with physics, collision, lives and score tracking."""

    def __init__(self, x: int, y: int) -> None:
        self.rect   = pygame.Rect(x, y, PL_W, PL_H)
        self.pos_x  = float(x)
        self.pos_y  = float(y)
        self.vel_x  = 0.0
        self.vel_y  = 0.0
        self.on_ground    = False
        self.facing_right = True
        self.lives        = START_LIVES
        self.score        = 0
        self.inv_timer    = 0   # counts down; > 0 → invincible
        self.anim_timer   = 0

    # ── movement ────────────────────────────────────────────────────────────

    def handle_input(self, keys: pygame.key.ScancodeWrapper) -> None:
        """Read left/right keys and set horizontal velocity."""
        self.vel_x = 0.0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -PL_SPD
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = PL_SPD
            self.facing_right = True

    def jump(self) -> None:
        """Decision point 1 – jump is only allowed when standing on ground."""
        if self.on_ground:
            self.vel_y = JMP_F
            self.on_ground = False

    def _apply_gravity(self) -> None:
        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPD:
            self.vel_y = MAX_FALL_SPD

    def move_and_collide(self, platforms: list) -> None:
        """
        Separate-axis collision resolution.

        Decision point 2 – horizontal wall collisions (left/right sides).
        Decision point 3 – vertical floor/ceiling collisions.
        """
        # ── horizontal ──────────────────────────────────────────────────────
        self.pos_x += self.vel_x
        self.rect.x = int(self.pos_x)

        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_x > 0:                    # hit right wall
                    self.rect.right = plat.rect.left
                elif self.vel_x < 0:                  # hit left wall
                    self.rect.left  = plat.rect.right
                self.pos_x  = float(self.rect.x)
                self.vel_x  = 0.0

        # Prevent leaving world on the left
        if self.rect.left < 0:
            self.rect.left = 0
            self.pos_x     = 0.0
            self.vel_x     = 0.0

        # ── vertical ────────────────────────────────────────────────────────
        self.on_ground = False
        self.pos_y    += self.vel_y
        self.rect.y    = int(self.pos_y)

        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_y >= 0:                   # falling → land on top
                    self.rect.bottom = plat.rect.top
                    self.on_ground   = True
                else:                                  # rising → hit ceiling
                    self.rect.top = plat.rect.bottom
                self.pos_y = float(self.rect.y)
                self.vel_y = 0.0

    def update(self, keys: pygame.key.ScancodeWrapper, platforms: list) -> None:
        self.handle_input(keys)
        self._apply_gravity()
        self.move_and_collide(platforms)
        if self.inv_timer > 0:
            self.inv_timer -= 1
        self.anim_timer += 1

    # ── damage / collectibles ────────────────────────────────────────────────

    def take_damage(self) -> bool:
        """
        Decision point 4 – damage is only applied when the player is NOT
        invincible (inv_timer == 0).  Returns True if damage was dealt.
        """
        if self.inv_timer > 0:
            return False
        self.lives    -= 1
        self.inv_timer = INV_FRM
        self.vel_y     = -8.0   # small knock-upward
        return True

    def collect_coin(self) -> None:
        self.score += 10

    def respawn(self, x: int, y: int) -> None:
        self.pos_x, self.pos_y = float(x), float(y)
        self.rect.topleft = (x, y)
        self.vel_x = self.vel_y = 0.0

    # ── drawing ─────────────────────────────────────────────────────────────

    def draw(self, surface: pygame.Surface, cam_x: int) -> None:
        # Blink every 6 frames while invincible
        if self.inv_timer > 0 and (self.inv_timer // 6) % 2 == 1:
            return

        dx = self.rect.x - cam_x
        dy = self.rect.y

        # Body (blue jacket)
        pygame.draw.rect(surface, BLUE,
                         (dx, dy + 14, PL_W, PL_H - 14), border_radius=3)

        # Head
        pygame.draw.ellipse(surface, SKIN,
                            (dx + 2, dy - 2, PL_W - 4, 18))

        # Hat brim + cap
        pygame.draw.rect(surface, RED,
                         (dx - 2, dy - 8, PL_W + 4, 7), border_radius=2)
        pygame.draw.rect(surface, RED,
                         (dx + 4, dy - 18, PL_W - 8, 12), border_radius=2)

        # Eye
        if self.facing_right:
            pygame.draw.circle(surface, WHITE, (dx + PL_W - 6, dy + 4), 3)
            pygame.draw.circle(surface, BLACK, (dx + PL_W - 5, dy + 5), 1)
        else:
            pygame.draw.circle(surface, WHITE, (dx + 6, dy + 4), 3)
            pygame.draw.circle(surface, BLACK, (dx + 5, dy + 5), 1)

        # Animated legs
        swing = int(math.sin(self.anim_timer * 0.25) * 5) if abs(self.vel_x) > 0 else 0
        pygame.draw.rect(surface, DARK_GRAY,
                         (dx + 2,          dy + PL_H - 10, 10, 10 + swing),
                         border_radius=2)
        pygame.draw.rect(surface, DARK_GRAY,
                         (dx + PL_W - 12,  dy + PL_H - 10, 10, 10 - swing),
                         border_radius=2)

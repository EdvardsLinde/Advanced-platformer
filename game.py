"""
Main game class.

State machine:
    menu → playing → level_complete → playing (next level)
                   → win
                   → game_over → playing (retry)

Logical decision points handled here (see numbered comments):
    1  Platform collision – horizontal walls
    2  Platform collision – vertical floor / ceiling
    3  Jump allowed only when on_ground
    4  Damage guarded by invincibility timer
    5  Enemy reversal at patrol boundaries
    6  Enemy stomp vs side-hit detection
    7  Lives reach zero → game over
    8  Goal reached → level complete or final victory
    9  Fall below screen → damage / game over
    10 Coin overlap → collection
"""

import sys
import pygame
from settings import *
from player import Player
from levels import load_level


class Game:
    def __init__(self) -> None:
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        self.font_big   = pygame.font.SysFont("Arial", 52, bold=True)
        self.font_med   = pygame.font.SysFont("Arial", 34)
        self.font_small = pygame.font.SysFont("Arial", 22)

        # Pre-render gradient sky once
        self._sky = pygame.Surface((SCREEN_W, SCREEN_H))
        top, bot = (80, 150, 230), (170, 220, 255)
        for y in range(SCREEN_H):
            r = top[0] + (bot[0] - top[0]) * y // SCREEN_H
            g = top[1] + (bot[1] - top[1]) * y // SCREEN_H
            b = top[2] + (bot[2] - top[2]) * y // SCREEN_H
            pygame.draw.line(self._sky, (r, g, b), (0, y), (SCREEN_W, y))

        self.state         = "menu"
        self.current_level = 1
        self.total_score   = 0
        self.cam_x         = 0.0

        # These are set by _load_level()
        self.player    = None
        self.platforms = []
        self.enemies   = []
        self.coins     = []
        self.goal      = None
        self.spawn_x   = 60
        self.spawn_y   = SCREEN_H - 80

    # ── level loading ────────────────────────────────────────────────────────

    def _load_level(self, n: int) -> None:
        plats, enemies, coins, goal, sx, sy = load_level(n)
        self.current_level = n
        self.platforms     = plats
        self.enemies       = enemies
        self.coins         = coins
        self.goal          = goal
        self.spawn_x, self.spawn_y = sx, sy
        self.player  = Player(sx, sy)
        self.cam_x   = 0.0
        self.state   = "playing"

    def _respawn(self) -> None:
        self.player.respawn(self.spawn_x, self.spawn_y)
        self.cam_x = 0.0

    # ── camera ───────────────────────────────────────────────────────────────

    def _update_camera(self) -> None:
        target    = self.player.rect.centerx - SCREEN_W // 2
        self.cam_x += (target - self.cam_x) * 0.12
        self.cam_x = max(0.0, self.cam_x)

    # ── update ───────────────────────────────────────────────────────────────

    def _update(self, keys: pygame.key.ScancodeWrapper) -> None:
        p = self.player
        p.update(keys, self.platforms)     # includes decisions 1, 2, 3, 4
        self._update_camera()

        for en in self.enemies:
            en.update()                    # decision 5 inside Enemy.update
        for c in self.coins:
            c.update()
        self.goal.update()

        # Decision 9 – fell below world ──────────────────────────────────────
        if p.rect.top > SCREEN_H + 60:
            if p.take_damage():            # decision 4 – invincibility check
                if p.lives <= 0:           # decision 7 – lives exhausted
                    self.total_score += p.score
                    self.state = "game_over"
                    return
                self._respawn()

        # Decision 6 – enemy interaction ─────────────────────────────────────
        for en in [e for e in self.enemies if e.alive]:
            if not p.rect.colliderect(en.rect):
                continue
            # Stomp: player is falling and their bottom is near or above enemy centre
            if p.vel_y > 0 and p.rect.bottom <= en.rect.centery + 12:
                en.alive  = False
                p.vel_y   = JMP_F * 0.55   # satisfying bounce
                p.collect_coin()            # bonus 10 pts per stomp
            else:
                # Side collision – deal damage
                if p.take_damage():        # decision 4
                    if p.lives <= 0:       # decision 7
                        self.total_score += p.score
                        self.state = "game_over"
                        return

        # Decision 10 – coin collection ──────────────────────────────────────
        for c in self.coins:
            if not c.collected and p.rect.colliderect(c.rect):
                c.collected = True
                p.collect_coin()

        # Decision 8 – goal reached ───────────────────────────────────────────
        if p.rect.colliderect(self.goal.rect):
            self.total_score += p.score
            if self.current_level >= TOTAL_LEVELS:
                self.state = "win"
            else:
                self.state = "level_complete"

    # ── drawing helpers ──────────────────────────────────────────────────────

    def _draw_world(self) -> None:
        cam = int(self.cam_x)
        self.screen.blit(self._sky, (0, 0))
        for plat in self.platforms:
            plat.draw(self.screen, cam)
        for c in self.coins:
            c.draw(self.screen, cam)
        self.goal.draw(self.screen, cam)
        for en in self.enemies:
            en.draw(self.screen, cam)
        self.player.draw(self.screen, cam)
        self._draw_hud()

    def _draw_hud(self) -> None:
        p = self.player
        # Lives as red hearts
        for i in range(p.lives):
            cx = 20 + i * 30
            pygame.draw.circle(self.screen, RED,      (cx - 4, 18), 8)
            pygame.draw.circle(self.screen, RED,      (cx + 4, 18), 8)
            pygame.draw.polygon(self.screen, RED,
                                [(cx - 12, 20), (cx + 12, 20), (cx, 34)])
            pygame.draw.circle(self.screen, (255, 100, 100), (cx - 3, 15), 3)

        # Score
        sc = self.font_small.render(f"Score: {p.score}", True, WHITE)
        self.screen.blit(sc, (SCREEN_W - sc.get_width() - 12, 8))

        # Coins remaining
        left = sum(1 for c in self.coins if not c.collected)
        cs = self.font_small.render(f"Coins: {left}", True, YELLOW)
        self.screen.blit(cs, (SCREEN_W - cs.get_width() - 12, 34))

        # Level indicator
        ls = self.font_small.render(
            f"Level {self.current_level}/{TOTAL_LEVELS}", True, WHITE)
        self.screen.blit(ls, (SCREEN_W // 2 - ls.get_width() // 2, 8))

    # ── screen renderers ─────────────────────────────────────────────────────

    def _draw_menu(self) -> None:
        self.screen.fill((15, 15, 55))
        cx = SCREEN_W // 2
        shadow = self.font_big.render(TITLE, True, BLACK)
        title  = self.font_big.render(TITLE, True, YELLOW)
        self.screen.blit(shadow, (cx - shadow.get_width() // 2 + 3, 93))
        self.screen.blit(title,  (cx - title.get_width()  // 2,     90))

        instructions = [
            ("ENTER / SPACE  –  Start",        200),
            ("← → / A D  –  Move",             250),
            ("↑ / W / SPACE  –  Jump",          290),
            ("ESC  –  Pause",                   330),
            ("",                                360),
            ("Stomp enemies from above to defeat them!", 390),
            ("Collect coins for bonus points.",          430),
            ("Reach the green flag to complete a level.",470),
            ("You have 3 lives.  Good luck!",            510),
        ]
        for text, y in instructions:
            surf = self.font_small.render(text, True,
                                          WHITE if text else GRAY)
            self.screen.blit(surf, (cx - surf.get_width() // 2, y))

    def _draw_overlay(self, alpha: int = 150) -> None:
        ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        ov.fill((0, 0, 0, alpha))
        self.screen.blit(ov, (0, 0))

    def _draw_paused(self) -> None:
        self._draw_overlay()
        cx = SCREEN_W // 2
        self._blit_centred(self.font_big,   "PAUSED",                WHITE, cx, 210)
        self._blit_centred(self.font_med,   "ESC – Resume",           GRAY,  cx, 300)
        self._blit_centred(self.font_small, "Q – Quit to main menu",  GRAY,  cx, 350)

    def _draw_game_over(self) -> None:
        self.screen.fill((20, 0, 0))
        cx = SCREEN_W // 2
        self._blit_centred(self.font_big,   "GAME OVER",                       RED,   cx, 170)
        self._blit_centred(self.font_med,   f"Total Score: {self.total_score}", WHITE, cx, 270)
        self._blit_centred(self.font_small, "ENTER – Try again",                GRAY,  cx, 360)
        self._blit_centred(self.font_small, "ESC – Main menu",                  GRAY,  cx, 395)

    def _draw_level_complete(self) -> None:
        self._draw_overlay(160)
        cx = SCREEN_W // 2
        self._blit_centred(self.font_big,   "LEVEL COMPLETE!",              YELLOW, cx, 180)
        self._blit_centred(self.font_med,   f"Score: {self.total_score}",   WHITE,  cx, 280)
        self._blit_centred(self.font_small, "ENTER – Next level",           GRAY,   cx, 370)

    def _draw_win(self) -> None:
        self.screen.fill((0, 18, 0))
        cx = SCREEN_W // 2
        self._blit_centred(self.font_big,   "YOU WIN!",                          YELLOW, cx, 150)
        self._blit_centred(self.font_med,   f"Final Score: {self.total_score}",  WHITE,  cx, 250)
        self._blit_centred(self.font_small, "All three levels cleared!",          GREEN,  cx, 320)
        self._blit_centred(self.font_small, "ENTER – Main menu",                  GRAY,   cx, 390)

    def _blit_centred(self, font: pygame.font.Font, text: str,
                      colour: tuple, cx: int, y: int) -> None:
        surf = font.render(text, True, colour)
        self.screen.blit(surf, (cx - surf.get_width() // 2, y))

    # ── event handling ───────────────────────────────────────────────────────

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type != pygame.KEYDOWN:
                continue

            k = event.key

            if self.state == "menu":
                if k in (pygame.K_RETURN, pygame.K_SPACE):
                    self.total_score = 0
                    self._load_level(1)

            elif self.state == "playing":
                if k in (pygame.K_UP, pygame.K_w, pygame.K_SPACE):
                    self.player.jump()          # decision 3 inside jump()
                if k == pygame.K_ESCAPE:
                    self.state = "paused"

            elif self.state == "paused":
                if k == pygame.K_ESCAPE:
                    self.state = "playing"
                if k == pygame.K_q:
                    self.state = "menu"

            elif self.state == "game_over":
                if k == pygame.K_RETURN:
                    self.total_score = 0
                    self._load_level(1)
                if k == pygame.K_ESCAPE:
                    self.state = "menu"

            elif self.state == "level_complete":
                if k == pygame.K_RETURN:
                    self._load_level(self.current_level + 1)

            elif self.state == "win":
                if k == pygame.K_RETURN:
                    self.state = "menu"

    # ── main loop ────────────────────────────────────────────────────────────

    def run(self) -> None:
        while True:
            self._handle_events()
            keys = pygame.key.get_pressed()

            if self.state == "playing":
                self._update(keys)
                self._draw_world()
            elif self.state == "menu":
                self._draw_menu()
            elif self.state == "paused":
                self._draw_world()
                self._draw_paused()
            elif self.state == "game_over":
                self._draw_game_over()
            elif self.state == "level_complete":
                self._draw_world()
                self._draw_level_complete()
            elif self.state == "win":
                self._draw_win()

            pygame.display.flip()
            self.clock.tick(FPS)

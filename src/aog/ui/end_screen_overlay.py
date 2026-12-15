"""
Classes or Structs:
    EndScreenOverlay: Draws the death screen and the victory screen.

Purpose:
    This module tells the player how the run ended and what to do next.
    On death it offers a rewind while Sand remains, otherwise death is final.
    On victory it shows kills and turns before a new run.

Description:
    EndScreenOverlay shades the whole screen and draws large centred text.
    It reads the world and the HudState snapshot for Sand and rewind availability.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import CYAN, GOLD, GREY, RED, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE
from aog.rendering.text_renderer import TextRenderer
from aog.ui.hud_state import HudState

CENTER_X = SCREEN_WIDTH // 2
CENTER_Y = SCREEN_HEIGHT // 2


class EndScreenOverlay:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text

    @staticmethod
    def _shade(screen: pygame.Surface, color: tuple[int, int, int, int]) -> None:
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill(color)
        screen.blit(shade, (0, 0))

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        if not hud.world.player.alive:
            self.draw_death(screen, hud)
        elif hud.world.won:
            self.draw_victory(screen, hud)

    def draw_death(self, screen: pygame.Surface, hud: HudState) -> None:
        t = self._text
        self._shade(screen, (20, 0, 0, 160))
        t.draw(screen, "YOU HAVE FALLEN", (CENTER_X, CENTER_Y - 80), RED, 72, center=True)
        if hud.can_rewind:
            t.draw(
                screen,
                f"Hold R to rewind time ({hud.sand} sand left)",
                (CENTER_X, CENTER_Y),
                CYAN,
                34,
                center=True,
            )
            t.draw(
                screen,
                "or press Enter to accept your fate",
                (CENTER_X, CENTER_Y + 40),
                GREY,
                26,
                center=True,
            )
        else:
            t.draw(
                screen,
                "The sands are spent. Death is final.",
                (CENTER_X, CENTER_Y),
                GREY,
                34,
                center=True,
            )
            t.draw(
                screen,
                "Press Enter to begin a new run",
                (CENTER_X, CENTER_Y + 40),
                WHITE,
                26,
                center=True,
            )

    def draw_victory(self, screen: pygame.Surface, hud: HudState) -> None:
        t, world = self._text, hud.world
        self._shade(screen, (20, 14, 0, 150))
        t.draw(screen, "VICTORY", (CENTER_X, CENTER_Y - 90), GOLD, 72, center=True)
        t.draw(
            screen,
            "You conquered all 10 floors of the Ashen Halls.",
            (CENTER_X, CENTER_Y),
            WHITE,
            34,
            center=True,
        )
        t.draw(
            screen,
            f"{world.kills} kills in {world.turn} turns",
            (CENTER_X, CENTER_Y + 40),
            GREY,
            26,
            center=True,
        )
        t.draw(
            screen,
            "Press Enter to begin a new run",
            (CENTER_X, CENTER_Y + 80),
            WHITE,
            26,
            center=True,
        )

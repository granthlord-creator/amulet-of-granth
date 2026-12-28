"""
Classes or Structs:
    EndScreenOverlay: Shows the death or the victory screen when a run is over.

Purpose:
    This module makes the end of a run unmistakable and tells the player what they can do.
    A death is explained by the DeathScreen, which has a window of its own.
    Victory shows how long the run took.

Description:
    EndScreenOverlay picks a screen from the world state inside the HudState.
    The large glass comes from HourglassPainter, and keys are drawn by KeyLine.
    It draws over the game, so the last moment stays visible behind it.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.ui.death_screen import DeathScreen
from aog.ui.hud_state import HudState
from aog.ui.key_line import AGAIN, TITLE, KeyLine
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS_LIGHT, SAND

CENTER_X = SCREEN_WIDTH // 2
WINDOW = pygame.Rect(CENTER_X - 300, SCREEN_HEIGHT // 2 - 240, 600, 476)
GLASS_SIZE = (33, 44)
GLASS_SCALE = 4
SAND_CYCLE = 4.0
QUIET_TIME = 5.0


class EndScreenOverlay:
    def __init__(self, theme: UiTheme, atlas: SpriteAtlas) -> None:
        self._theme = theme
        self._death = DeathScreen(theme, atlas)
        self._won_at: float | None = None

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        if not hud.world.player.alive:
            self._death.draw(screen, hud)
        elif not hud.world.won:
            self._won_at = None
        else:
            if self._won_at is None:
                self._won_at = hud.clock
            if hud.clock - self._won_at >= QUIET_TIME:
                self.draw_victory(screen, hud)

    def draw_victory(self, screen: pygame.Surface, hud: HudState) -> None:
        world = hud.world
        self._theme.frames.dim(screen, (30, 22, 6, 160))
        self._theme.frames.window(screen, WINDOW)
        self._theme.headings.draw(screen, "Victory", CENTER_X, WINDOW.y + 24, 48, BRASS_LIGHT)
        fill = 1 - hud.clock % SAND_CYCLE / SAND_CYCLE
        glass = self._theme.hourglass.glass(*GLASS_SIZE, fill, int(hud.clock * 12), GLASS_SCALE)
        screen.blit(glass, (CENTER_X - glass.get_width() // 2, WINDOW.y + 100))
        text, y = self._theme.text, WINDOW.y + 314
        name = hud.hero.full_name(hud.rules.content)
        text.draw(screen, name, (CENTER_X, y - 28), BRASS_LIGHT, center=True)
        line = f"conquered all {hud.rules.content.last_floor} floors."
        text.draw(screen, line, (CENTER_X, y), BODY, center=True)
        facts = f"{world.kills} kills in {world.turn} turns"
        text.draw(screen, facts, (CENTER_X, y + 28), SAND, center=True)
        KeyLine.draw(self._theme, screen, "Enter", AGAIN, CENTER_X, y + 64, shifted=True)
        KeyLine.draw(self._theme, screen, "Enter", TITLE, CENTER_X, y + 98)

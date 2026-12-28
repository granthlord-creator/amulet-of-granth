"""
Classes or Structs:
    EndScreenOverlay: Draws the death and the victory screen.

Purpose:
    This module makes the end of a run unmistakable and tells the player what they can do.
    An hourglass with sand left offers a rewind, and a broken one means death is final.
    Victory shows how long the run took.

Description:
    EndScreenOverlay picks a screen from the world state inside the HudState.
    The large glass comes from HourglassPainter, and keys are drawn as key caps.
    It draws over the game, so the last moment stays visible behind it.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.systems.bosses.boss_rules import BossRules
from aog.ui.hud_state import HudState
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS_LIGHT, LOSS, MUTED, SAND, TIME

CENTER_X = SCREEN_WIDTH // 2
WINDOW = pygame.Rect(CENTER_X - 300, SCREEN_HEIGHT // 2 - 230, 600, 440)
GLASS_SIZE = (33, 44)
GLASS_SCALE = 4
TITLE_SIZES = (48, 34, 26)
SAND_CYCLE = 4.0
QUIET_TIME = 5.0


class EndScreenOverlay:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self._won_at: float | None = None

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        if not hud.world.player.alive:
            self.draw_death(screen, hud)
        elif not hud.world.won:
            self._won_at = None
        else:
            if self._won_at is None:
                self._won_at = hud.clock
            if hud.clock - self._won_at >= QUIET_TIME:
                self.draw_victory(screen, hud)

    def draw_death(self, screen: pygame.Surface, hud: HudState) -> None:
        self._theme.frames.dim(screen, (40, 4, 12, 170))
        title = f"{hud.hero.full_name(hud.rules.content)} has fallen"
        self._window(screen, title, LOSS, hud, broken=not hud.can_rewind)
        text, y = self._theme.text, WINDOW.y + 300
        if hud.can_rewind:
            plural = "s" * (hud.revive_turns != 1)
            sands = f"Spend all your Sands to go back {hud.revive_turns} turn{plural}."
            text.draw(screen, sands, (CENTER_X, y), TIME, center=True)
            self._key_line(screen, "rewind", "Take back your death", y + 40)
            self._key_line(screen, "Enter", "Accept your fate", y + 76)
        else:
            boss = BossRules.opponent(hud.world)
            reason = "Your Sands are spent. " if hud.sands_revive else ""
            reason = reason if boss is None else f"{boss.name} has won. "
            text.draw(screen, f"{reason}Death is final.", (CENTER_X, y), MUTED, center=True)
            self._key_line(screen, "Enter", "Begin again", y + 50)

    def draw_victory(self, screen: pygame.Surface, hud: HudState) -> None:
        world = hud.world
        self._theme.frames.dim(screen, (30, 22, 6, 160))
        self._window(screen, "Victory", BRASS_LIGHT, hud)
        text, y = self._theme.text, WINDOW.y + 314
        name = hud.hero.full_name(hud.rules.content)
        text.draw(screen, name, (CENTER_X, y - 28), BRASS_LIGHT, center=True)
        line = f"conquered all {hud.rules.content.last_floor} floors."
        text.draw(screen, line, (CENTER_X, y), BODY, center=True)
        facts = f"{world.kills} kills in {world.turn} turns"
        text.draw(screen, facts, (CENTER_X, y + 28), SAND, center=True)
        self._key_line(screen, "Enter", "Begin again", y + 70)

    def _window(
        self,
        screen: pygame.Surface,
        title: str,
        color: tuple[int, int, int],
        hud: HudState,
        broken: bool = False,
    ) -> None:
        self._theme.frames.window(screen, WINDOW)
        size = self._theme.text.fonts.fitting(title, TITLE_SIZES, WINDOW.w - 40)
        self._theme.headings.draw(screen, title, CENTER_X, WINDOW.y + 24, size, color)
        fill = 1 - hud.clock % SAND_CYCLE / SAND_CYCLE
        glass = self._theme.hourglass.glass(
            *GLASS_SIZE, fill, int(hud.clock * 12), GLASS_SCALE, broken=broken
        )
        screen.blit(glass, (CENTER_X - glass.get_width() // 2, WINDOW.y + 100))

    def _key_line(self, screen: pygame.Surface, key: str, label: str, y: int) -> None:
        keys, text = self._theme.keys, self._theme.text
        x = CENTER_X - (keys.width(key) + 10 + text.fonts.width(label, 22)) // 2
        used = keys.draw(screen, key, (x, y))
        text.draw(screen, label, (x + used + 10, y + 5), BODY)

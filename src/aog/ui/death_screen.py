"""
Classes or Structs:
    DeathScreen: Window that tells how the hero died and what can still be done.

Purpose:
    This module makes a death understandable.
    It names the killer and lists the last hits with their damage, type and the health left.
    An hourglass with sand left offers a rewind, and a broken one means death is final.

Description:
    DeathScreen asks DeathReport for the words and only places them.
    The killer's portrait is its sprite from the SpriteAtlas, enlarged once and kept.
    Texts that are too long for their column are cut, because champions have long names.
"""

from __future__ import annotations

import pygame

from aog.ecs.wound import Wound
from aog.rendering.constants import SCREEN_WIDTH
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.facts.death_report import DeathReport
from aog.ui.hud_state import HudState
from aog.ui.key_line import AGAIN, TITLE, KeyLine
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS_LIGHT, FAINT, LOSS, MANA_TEXT, MUTED, SAND, TIME

CENTER_X = SCREEN_WIDTH // 2
WINDOW = pygame.Rect(CENTER_X - 400, 70, 800, 594)
TITLE_SIZES = (48, 34, 26)
KILLER_SIZES = (34, 26)
PORTRAIT = 96
TEXT_X, TEXT_W = 152, 520
GLASS_SIZE, GLASS_SCALE = (33, 44), 2
SAND_CYCLE = 4.0
TABLE_TOP, ROW = 226, 25
TURN_RIGHT, SOURCE_X, CAUSE_X, KIND_X, AMOUNT_RIGHT, HEALTH_RIGHT = 76, 96, 356, 536, 700, 772
SOURCE_W, CAUSE_W = 250, 170
KIND_COLORS = {
    "physical": BODY,
    "fire": (255, 150, 70),
    "frost": (150, 210, 255),
    "lightning": (240, 230, 120),
    "poison": (140, 220, 100),
    "blood": LOSS,
    "magic": MANA_TEXT,
}


class DeathScreen:
    def __init__(self, theme: UiTheme, atlas: SpriteAtlas) -> None:
        self._theme = theme
        self._atlas = atlas
        self._portraits: dict[str, pygame.Surface] = {}

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        theme, report = self._theme, DeathReport.of(hud.world, hud.rules.content, hud.sand)
        theme.frames.dim(screen, (40, 4, 12, 170))
        theme.frames.window(screen, WINDOW)
        title = f"{hud.hero.full_name(hud.rules.content)} has fallen"
        size = theme.text.fonts.fitting(title, TITLE_SIZES, WINDOW.w - 40)
        theme.headings.draw(screen, title, CENTER_X, WINDOW.y + 22, size, LOSS)
        self._draw_killer(screen, report)
        self._draw_glass(screen, hud)
        theme.frames.divider(screen, WINDOW.x + 28, WINDOW.y + 204, WINDOW.w - 56)
        self._draw_hits(screen, report)
        theme.frames.divider(screen, WINDOW.x + 28, WINDOW.y + 442, WINDOW.w - 56)
        self._draw_ways_out(screen, hud)

    def _draw_killer(self, screen: pygame.Surface, report: DeathReport) -> None:
        text, x, y = self._theme.text, WINDOW.x + TEXT_X, WINDOW.y + 86
        box = pygame.Rect(WINDOW.x + 32, y, PORTRAIT + 8, PORTRAIT + 8)
        self._theme.frames.slot(screen, box)
        if report.sprite:
            face = self._portrait(report.sprite)
            screen.blit(face, face.get_rect(center=box.center))
        size = text.fonts.fitting(report.killer, KILLER_SIZES, TEXT_W)
        killer = self.cut(report.killer, size, TEXT_W)
        text.draw(screen, killer, (x, y), BRASS_LIGHT, size)
        text.draw(screen, report.blow, (x, y + 32), BODY)
        for index, fact in enumerate(report.facts):
            text.draw(screen, fact, (x, y + 64 + index * 22), MUTED)

    def _portrait(self, kind: str) -> pygame.Surface:
        if kind not in self._portraits:
            sprite = self._atlas.monster(kind)[0]
            sprite = sprite.subsurface(sprite.get_bounding_rect())
            scale = max(1, PORTRAIT // max(sprite.get_size()))
            self._portraits[kind] = pygame.transform.scale_by(sprite, scale)
        return self._portraits[kind]

    def _draw_glass(self, screen: pygame.Surface, hud: HudState) -> None:
        fill = 1 - hud.clock % SAND_CYCLE / SAND_CYCLE
        frame, broken = int(hud.clock * 12), not hud.can_rewind
        glass = self._theme.hourglass.glass(*GLASS_SIZE, fill, frame, GLASS_SCALE, broken=broken)
        screen.blit(glass, (WINDOW.right - 32 - glass.get_width(), WINDOW.y + 92))

    def _draw_hits(self, screen: pygame.Surface, report: DeathReport) -> None:
        text, x, y = self._theme.text, WINDOW.x, WINDOW.y + TABLE_TOP
        text.draw(screen, "Turn", (x + TURN_RIGHT, y), FAINT, right=True)
        for label, left in (("From", SOURCE_X), ("What", CAUSE_X), ("Type", KIND_X)):
            text.draw(screen, label, (x + left, y), FAINT)
        text.draw(screen, "Damage", (x + AMOUNT_RIGHT, y), FAINT, right=True)
        text.draw(screen, "Health", (x + HEALTH_RIGHT, y), FAINT, right=True)
        for index, wound in enumerate(report.rows, start=1):
            self._draw_hit(screen, wound, y + index * ROW, newest=index == 1)

    def _draw_hit(self, screen: pygame.Surface, wound: Wound, y: int, newest: bool) -> None:
        text, x, plain = self._theme.text, WINDOW.x, BODY if newest else MUTED
        color = KIND_COLORS.get(wound.kind, BODY)
        text.draw(screen, str(wound.turn), (x + TURN_RIGHT, y), plain, right=True)
        source = self.cut(wound.source or "-", 22, SOURCE_W)
        text.draw(screen, source, (x + SOURCE_X, y), plain)
        text.draw(screen, self.cause(wound), (x + CAUSE_X, y), plain)
        text.draw(screen, wound.kind.capitalize(), (x + KIND_X, y), color)
        amount, left = str(wound.amount), str(wound.left)
        text.draw(screen, amount, (x + AMOUNT_RIGHT, y), color, right=True)
        text.draw(screen, left, (x + HEALTH_RIGHT, y), plain if wound.left else LOSS, right=True)

    def cause(self, wound: Wound) -> str:
        """What hit, with its crit or the number of ticks, which are never cut off."""
        note = ", crit" if wound.crit else f" x{wound.count}" if wound.count > 1 else ""
        room = CAUSE_W - self._theme.text.fonts.width(note, 22)
        return self.cut(wound.cause, 22, room) + note

    def cut(self, words: str, size: int, width: int) -> str:
        """The text, shortened with dots until it fits."""
        fonts = self._theme.text.fonts
        if fonts.width(words, size) <= width:
            return words
        while words and fonts.width(f"{words}...", size) > width:
            words = words[:-1]
        return f"{words.rstrip()}..."

    def _draw_ways_out(self, screen: pygame.Surface, hud: HudState) -> None:
        theme, y = self._theme, WINDOW.y + 462
        if hud.can_rewind:
            plural = "s" * (hud.revive_turns != 1)
            sands = f"Spend all your Time Sands to go back {hud.revive_turns} turn{plural}."
            theme.text.draw(screen, sands, (CENTER_X, y), TIME, center=True)
            KeyLine.draw(theme, screen, "rewind", "Take back your death", CENTER_X, y + 26)
            KeyLine.draw(theme, screen, "Enter", "Accept your fate", CENTER_X, y + 56)
            KeyLine.draw(theme, screen, "Enter", AGAIN, CENTER_X, y + 86, shifted=True)
            return
        boss = BossRules.opponent(hud.world)
        reason = "Your Time Sands are spent. " if hud.sands_revive else ""
        reason = reason if boss is None else f"{boss.name} has won. "
        theme.text.draw(screen, f"{reason}Death is final.", (CENTER_X, y), SAND, center=True)
        KeyLine.draw(theme, screen, "Enter", AGAIN, CENTER_X, y + 38, shifted=True)
        KeyLine.draw(theme, screen, "Enter", TITLE, CENTER_X, y + 72)

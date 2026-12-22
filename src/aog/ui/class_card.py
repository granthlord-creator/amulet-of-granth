"""
Classes or Structs:
    ClassCard: One selectable card on the class screen.

Purpose:
    This module shows what a class gives, separately from what its starting gear gives.
    One mixed list of numbers made it impossible to tell the two apart.
    Growth from levels is shown too, because it shapes the whole run.

Description:
    The card has four sections for class, levels, gear and the result of all three.
    Attribute tubes share one scale, so the classes can be compared by eye.
    Numbers come from the class template, the ItemDescriber and the StatsSystem.
"""

from __future__ import annotations

from collections import Counter

import pygame

from aog.app.game_assets import GameAssets
from aog.content.constants import STAT_NAMES, STATS
from aog.factories.player_factory import PlayerFactory
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import (
    BODY,
    BRASS_LIGHT,
    GAIN,
    GLASS_LIFT,
    LOSS,
    MUTED,
    SAND,
    SOURCE_COLORS,
    TIME,
)

SIZE = (560, 560)
PADDING = 26
FIGURE = 112
ROW = 24


class ClassCard:
    def __init__(self, theme: UiTheme, assets: GameAssets, class_key: str) -> None:
        self._theme = theme
        self._assets = assets
        self._template = assets.content.classes[class_key]
        self._derived = assets.rules.stats.derive(PlayerFactory(assets.content).create(class_key))
        self._most = max(max(c.stats.values()) for c in assets.content.classes.values())

    def growth(self) -> str:
        """What a full cycle of level-ups adds, for example +2 Strength."""
        counts = Counter(self._template.level_stats)
        gains = ", ".join(f"+{counts[stat]} {STAT_NAMES[stat]}" for stat in STATS if counts[stat])
        return f"Every {len(self._template.level_stats)} levels: {gains}"

    def gear(self) -> list[tuple[str, str]]:
        """Name and effect of each starting item, with pairs shown once."""
        items = Counter(self._template.gear.values())
        rows = []
        for key, count in items.items():
            item = self._assets.content.item(key)
            each = " each" if count > 1 else ""
            name = f"{count} x {item.name}" if count > 1 else item.name
            rows.append((name, self._assets.describer.summary(item) + each))
        return rows

    def draw(self, screen: pygame.Surface, card: pygame.Rect, chosen: bool) -> None:
        text, template = self._theme.text, self._template
        frame = self._theme.frames.window if chosen else self._theme.frames.quiet
        frame(screen, card)
        x, right = card.x + PADDING, card.right - PADDING
        figure = self._assets.atlas.figure(dict(template.gear), template.tunic, FIGURE)
        screen.blit(figure, (x, card.y + 18))
        name_x = x + FIGURE + 20
        color = BRASS_LIGHT if chosen else MUTED
        text.draw(screen, template.name, (name_x, card.y + 34), color, 48)
        blurb = text.wrap(template.blurb, right - name_x)
        for i, line in enumerate(blurb):
            text.draw(screen, line, (name_x, card.y + 80 + i * 22), BODY)
        y = self._section(screen, card, card.y + 142, "The class gives", SOURCE_COLORS["class"])
        for stat in STATS:
            value = template.stats[stat]
            text.draw(screen, STAT_NAMES[stat], (x, y), BODY)
            tube = pygame.Rect(x + 138, y + 3, 280, 8)
            self._theme.frames.bar(screen, tube, value / self._most, SAND, GLASS_LIFT)
            text.draw(screen, str(value), (right, y), SAND, right=True)
            y += ROW
        y = self._section(screen, card, y + 6, "Levels give", SOURCE_COLORS["level"])
        text.draw(screen, self.growth(), (x, y), BODY)
        per_level = self._assets.content.progression.hp_per_level
        text.draw(screen, f"Every level: +{per_level} Health", (x, y + ROW), BODY)
        y = self._section(screen, card, y + ROW * 2 + 6, "Starting gear gives", GAIN)
        for name, effect in self.gear():
            text.draw(screen, name, (x, y), BODY)
            text.draw(screen, effect, (right, y), GAIN, right=True)
            y += ROW
        self._draw_result(screen, card)

    def _section(
        self, screen: pygame.Surface, card: pygame.Rect, y: int, title: str, color
    ) -> int:
        width = self._theme.text.draw(screen, title, (card.x + PADDING, y), color)
        line_x = card.x + PADDING + width + 12
        screen.fill(GLASS_LIFT, (line_x, y + 6, card.right - PADDING - line_x, 2))
        return y + ROW + 2

    def _draw_result(self, screen: pygame.Surface, card: pygame.Rect) -> None:
        d = self._derived
        extra = f" +{d.elemental}" if d.elemental else ""
        y = self._section(screen, card, card.bottom - 70, "All together", BODY)
        x = card.x + PADDING - 2
        for icon, color, value in (
            ("heart", LOSS, str(d.max_hp)),
            ("sword", BODY, f"{d.phys_min}-{d.phys_max}{extra}"),
            ("shield", TIME, str(d.defense)),
            ("star", SAND, f"{d.crit}% crit"),
            ("boot", BRASS_LIGHT, f"{d.dodge}% dodge"),
        ):
            x += self._theme.icons.draw(screen, icon, color, (x, y - 2)) + 4
            x += self._theme.text.draw(screen, value, (x, y + 2), BODY) + 16

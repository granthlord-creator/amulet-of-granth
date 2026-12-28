"""
Classes or Structs:
    InventoryStatsPanel: Table of attributes and combat numbers with their sources.

Purpose:
    This module shows where every number of the character comes from.
    Race, class, level, perk, gear and magic bonuses each have their own column and colour.
    Pointing at any row lists the single items and effects behind it.

Description:
    InventoryStatsPanel reads StatBreakdown values from the StatBreakdownSystem in GameRules.
    The row_at method finds the row under the mouse, and hint returns its tooltip lines.
    The same source colours are used in the table and in the tooltips.
"""

from __future__ import annotations

import pygame

from aog.content.constants import RESIST_NAMES, STAT_NAMES, STATS
from aog.systems.constants import IMMUNE, MAX_MITIGATION
from aog.systems.defense_rules import DefenseRules
from aog.systems.derived_stats import DerivedStats
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.systems.stat_source import CLASS, GEAR, LEVEL, MAGIC, PERK, RACE
from aog.ui.hud_state import HudState
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import (
    BODY,
    BRASS_LIGHT,
    FAINT,
    GLASS_LIFT,
    LOSS,
    MANA_TEXT,
    MUTED,
    SAND,
    SOURCE_COLORS,
    TIME,
)
from aog.ui.tooltip import Line

X, RIGHT = 424, 850
ATTRIBUTE_TOP, COMBAT_TOP, ROW = 114, 298, 29
COLUMNS = (
    (RACE, "Race", 564),
    (CLASS, "Class", 616),
    (LEVEL, "Lvl", 655),
    (PERK, "Perk", 702),
    (GEAR, "Gear", 748),
    (MAGIC, "Magic", 798),
)
ATTRIBUTE_HINTS = {
    "str": "Each point makes weapons hit 3% harder, every 8 add 1.",
    "vit": "Each point adds 2 health.",
    "dex": "Each point adds 1% crit, 1.5% dodge, 1 stealth and 3% bow damage.",
    "int": "Each point adds 3 mana and 5% spell and ability damage.",
    "spd": "10 is normal. Higher means you act more often.",
}
COMBAT_ROWS: tuple[tuple[str, str, str, tuple[int, int, int], str], ...] = (
    ("max_hp", "heart", "Health", LOSS, "Mostly Vitality"),
    ("max_mana", "gem", "Mana", MANA_TEXT, "3 per Intelligence"),
    ("damage", "sword", "Damage", BODY, "Weapon and Strength"),
    ("shot", "bow", "Shot damage", BODY, "Bow, ammo and Dexterity"),
    ("elemental", "flame", "Elemental", SOURCE_COLORS[MAGIC], "Only from gear"),
    ("defense", "shield", "Defense", TIME, "Softens physical hits"),
    ("crit", "star", "Crit", SAND, "Hits much harder"),
    ("dodge", "boot", "Dodge", BRASS_LIGHT, "Avoids a hit fully"),
    ("stealth", "cloak", "Stealth", MUTED, "Harder to notice"),
    ("attack_time", "clock", "Swing time", MUTED, "Lower is faster"),
    ("max_sand", "sand", "Sands", SAND, "For rewinds and rests"),
)
ROLLED = frozenset({"damage", "shot"})
PERCENT = frozenset({"crit", "dodge", "attack_time", *RESIST_NAMES})
RESIST_TOP = COMBAT_TOP + len(COMBAT_ROWS) * ROW + 24
RESIST_COLORS = {
    "fire": (240, 130, 70),
    "frost": (130, 200, 240),
    "storm": (235, 220, 110),
    "venom": (130, 210, 100),
}


class InventoryStatsPanel:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    @staticmethod
    def row_rect(key: str) -> pygame.Rect:
        if key in RESIST_NAMES:
            row, column = divmod(list(RESIST_NAMES).index(key), 2)
            half = (RIGHT - X) // 2
            return pygame.Rect(X - 8 + column * half, RESIST_TOP - 4 + row * ROW, half, ROW)
        if key in STATS:
            top = ATTRIBUTE_TOP + STATS.index(key) * ROW
        else:
            top = COMBAT_TOP + [row[0] for row in COMBAT_ROWS].index(key) * ROW
        return pygame.Rect(X - 8, top - 4, RIGHT - X + 16, ROW)

    @classmethod
    def row_at(cls, pos: tuple[int, int]) -> str | None:
        keys = (*STATS, *(row[0] for row in COMBAT_ROWS), *RESIST_NAMES)
        return next((key for key in keys if cls.row_rect(key).collidepoint(pos)), None)

    @classmethod
    def hint(cls, hud: HudState, key: str) -> list[Line]:
        """Tooltip with every single source of one row."""
        parts = hud.rules.breakdown.breakdown(hud.world, key)
        unit = "%" if key in PERCENT else ""
        names = STAT_NAMES | {element: f"{n} resistance" for element, n in RESIST_NAMES.items()}
        name = names.get(key) or next(row[2] for row in COMBAT_ROWS if row[0] == key)
        value = f"{parts.total}{unit}"
        if key in ROLLED and parts.total:
            value = cls._value(hud, hud.rules.stats.derive(hud.world.player), key)
        lines: list[Line] = [(f"{name} {value}", BRASS_LIGHT)]
        for source in parts.sources:
            sign = "" if key == "attack_time" else "+" if source.amount > 0 else ""
            color = LOSS if source.amount < 0 else SOURCE_COLORS[source.kind]
            lines.append((f"  {sign}{source.amount}{unit}  {source.label}", color))
        if not parts.sources:
            empty = "Nothing adds to this yet"
            if key == "shot":
                empty = "Wear a bow or crossbow and ammo"
            lines.append((f"  {empty}", FAINT))
        if key in ATTRIBUTE_HINTS:
            lines.append((ATTRIBUTE_HINTS[key], MUTED))
        elif key == "defense":
            lines.append((f"You take {DefenseRules.summary(parts.total)}.", MUTED))
            lines.append((f"The limit is {MAX_MITIGATION}%.", MUTED))
        elif key in RESIST_NAMES:
            immune = parts.total >= IMMUNE
            note = "You are immune." if immune else f"The limit is {MAX_MITIGATION}%."
            lines.append((note, MUTED))
        elif key in ROLLED and parts.total:
            lines.append(("Each hit rolls up to 2 more.", MUTED))
        return lines

    def draw(self, screen: pygame.Surface, hud: HudState, mouse: tuple[int, int]) -> None:
        hovered = self.row_at(mouse)
        if hovered is not None:
            screen.fill(GLASS_LIFT, self.row_rect(hovered))
        self._draw_attributes(screen, hud)
        self._theme.frames.divider(screen, X, COMBAT_TOP - 28, RIGHT - X)
        self._draw_combat(screen, hud)
        self._theme.frames.divider(screen, X, RESIST_TOP - 12, RIGHT - X)
        self._draw_resists(screen, hud)

    def _draw_attributes(self, screen: pygame.Surface, hud: HudState) -> None:
        text, head = self._theme.text, ATTRIBUTE_TOP - 28
        for kind, label, right in COLUMNS:
            text.draw(screen, label, (right, head), SOURCE_COLORS[kind], right=True)
        text.draw(screen, "Total", (RIGHT, head), BODY, right=True)
        for stat in STATS:
            y = self.row_rect(stat).y + 4
            text.draw(screen, STAT_NAMES[stat], (X, y + 2), BODY)
            parts = hud.rules.breakdown.breakdown(hud.world, stat)
            for kind, _, right in COLUMNS:
                amount = parts.amount(kind)
                label = f"{amount:+d}" if amount and kind != CLASS else str(amount or "-")
                color = LOSS if amount < 0 else SOURCE_COLORS[kind] if amount else FAINT
                text.draw(screen, label, (right, y + 2), color, right=True)
            text.draw(screen, str(parts.total), (RIGHT, y + 2), BODY, right=True)

    def _draw_combat(self, screen: pygame.Surface, hud: HudState) -> None:
        text, derived = self._theme.text, hud.rules.stats.derive(hud.world.player)
        for key, icon, label, color, note in COMBAT_ROWS:
            y = self.row_rect(key).y + 4
            self._theme.icons.draw(screen, icon, color, (X, y - 2))
            text.draw(screen, label, (X + 28, y + 2), BODY)
            text.draw(screen, self._value(hud, derived, key), (X + 150, y + 2), color)
            if key == "defense":
                note = DefenseRules.summary(derived.defense)
            text.draw(screen, note, (RIGHT, y + 2), FAINT, right=True)

    def _draw_resists(self, screen: pygame.Surface, hud: HudState) -> None:
        resists = hud.rules.stats.derive(hud.world.player).resists
        for element, name in RESIST_NAMES.items():
            rect, value = self.row_rect(element), resists[element]
            shown = "immune" if value >= IMMUNE else f"{value}%"
            color = LOSS if value < 0 else RESIST_COLORS[element] if value else FAINT
            self._theme.text.draw(screen, f"{name} resist", (rect.x + 8, rect.y + 6), BODY)
            self._theme.text.draw(screen, shown, (rect.right - 20, rect.y + 6), color, right=True)

    @staticmethod
    def _value(hud: HudState, derived: DerivedStats, key: str) -> str:
        if key == "max_hp":
            return f"{hud.world.player.health.hp}/{derived.max_hp}"
        if key == "max_mana":
            mana, player = hud.rules.mana, hud.world.player
            return f"{mana.current(player)}/{mana.max_mana(player)}"
        if key == "damage":
            damages = (derived.phys_min, derived.phys_max)
            return "-".join(str(SetupTraits.shown(damage, derived.mods)) for damage in damages)
        if key == "shot":
            ranged, player = hud.rules.ranged, hud.world.player
            power = ranged.shot_power(player, ranged.loadout(player))
            damages = (SetupTraits.shown(damage, derived.mods) for damage in (power, power + 2))
            return "-".join(map(str, damages)) if power else "-"
        if key == "max_sand":
            return f"{hud.sand}/{derived.max_sand}"
        return f"{getattr(derived, key)}{'%' if key in PERCENT else ''}"

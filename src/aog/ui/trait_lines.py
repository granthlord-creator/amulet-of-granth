"""
Classes or Structs:
    TraitLines: Builds the lines that describe a race or a class on its own.

Purpose:
    This module says what the race gives and what the class gives, never both at once.
    The two were listed together before, so nobody could tell them apart.
    The character screen and the character sheet show the same words.

Description:
    TraitLines reads RaceTemplate and PlayerClassTemplate values and returns tooltip lines.
    Attribute points come first, then strengths in green and drawbacks in red.
    It is pure logic without drawing, so it can be tested without a window.
"""

from __future__ import annotations

from aog.content.constants import STATS
from aog.content.player_class_template import PlayerClassTemplate
from aog.content.race_template import RaceTemplate
from aog.ui.hud_state import HudState
from aog.ui.theme.constants import BODY, GAIN, LOSS, SOURCE_COLORS
from aog.ui.tooltip import Line

SHORT_STATS = {"str": "Str", "vit": "Vit", "dex": "Dex", "int": "Int", "spd": "Speed"}


class TraitLines:
    @staticmethod
    def points(stats: dict[str, int], signed: bool) -> str:
        """Attribute points on one line, for example +3 Str, -1 Dex."""
        parts = [
            f"{stats[key]:+d} {SHORT_STATS[key]}" if signed else f"{SHORT_STATS[key]} {stats[key]}"
            for key in STATS
            if stats.get(key)
        ]
        return ", ".join(parts) or "No attribute changes"

    @staticmethod
    def pros_and_cons(template: RaceTemplate | PlayerClassTemplate) -> list[Line]:
        return [(f"+ {pro}", GAIN) for pro in template.pros] + [
            (f"- {con}", LOSS) for con in template.cons
        ]

    @classmethod
    def sheet(cls, hud: HudState) -> list[Line]:
        """Tooltip for the hero's portrait: the race first, then the class."""
        modifiers, player = hud.rules.modifiers, hud.world.player
        race, klass = modifiers.race(player), modifiers.player_class(player)
        return [
            (f"{race.name} (race)", SOURCE_COLORS["race"]),
            (cls.points(race.stats, signed=True), BODY),
            *cls.pros_and_cons(race),
            (f"{klass.name} (class)", SOURCE_COLORS["class"]),
            (cls.points(klass.stats, signed=False), BODY),
            *cls.pros_and_cons(klass),
        ]

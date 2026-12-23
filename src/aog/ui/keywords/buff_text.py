"""
Classes or Structs:
    BuffText: Says in plain words what an active effect does.

Purpose:
    This module explains the effect labels above the health bar.
    Names like Granite or Braced mean nothing until someone says what they change.
    Every number comes from the rules, so the text can never disagree with the game.

Description:
    BuffText builds a sentence from the effect's BuffBonus when it has one.
    The remaining effects have a sentence in TEXTS that is filled in with rule constants.
    It is pure logic and returns a plain string.
"""

from __future__ import annotations

from aog.content.constants import STAT_NAMES
from aog.systems.constants import (
    BUFF_BONUSES,
    ELVEN_GRACE_DODGE,
    GUARD_BUFFS,
    HASTE_SPEED,
    IRON_WILL_DEFENSE,
    MIGHT_DAMAGE,
    RAGE_DAMAGE_PCT,
    RAGE_DEFENSE,
    SLOTH_SPEED,
    STONESKIN_DEFENSE,
)

TEXTS: dict[str, str] = {
    "haste": f"+{HASTE_SPEED} Speed.",
    "sloth": f"-{SLOTH_SPEED} Speed.",
    "might": f"+{MIGHT_DAMAGE} weapon damage.",
    "stoneskin": f"+{STONESKIN_DEFENSE} Defense.",
    "rage": (
        f"+{RAGE_DAMAGE_PCT}% damage, but -{RAGE_DEFENSE} Defense. "
        "You can't read scrolls or heal over time."
    ),
    "elven_grace": f"+{ELVEN_GRACE_DODGE}% dodge.",
    "iron_will": f"+{IRON_WILL_DEFENSE} Defense, and you can't be poisoned.",
    "hidden": "Enemies can't notice you. It ends when you hit something.",
    "mist": "Nothing can hit you.",
    "statue": "Nothing can hit you, but you can't act.",
    "brace": f"You take {GUARD_BUFFS['brace']}% less damage.",
    "holy_guard": f"You take {GUARD_BUFFS['holy_guard']}% less damage.",
    "ambush": "Your next hit counts as a backstab.",
    "poisoned_blade": "Your hits poison.",
}


class BuffText:
    @staticmethod
    def of(buff: str) -> str:
        bonus = BUFF_BONUSES.get(buff)
        if bonus is None:
            return TEXTS.get(buff, "")
        parts = [f"{value:+d} {STAT_NAMES[stat]}" for stat, value in bonus.stats.items()]
        for value, unit in (
            (bonus.damage_pct, "% damage"),
            (bonus.defense, " Defense"),
            (bonus.thorns, " thorns"),
            (bonus.lifesteal, "% lifesteal"),
            (bonus.regen, " regeneration"),
        ):
            if value:
                parts.append(f"{value:+d}{unit}")
        return ", ".join(parts) + "."

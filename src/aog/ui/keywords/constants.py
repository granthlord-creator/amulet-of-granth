"""
Classes or Structs:
    None

Purpose:
    This module holds the words that explain themselves in tooltips.
    One place for all explanations keeps their tone and length alike.
    Changing a rule means changing only one sentence here.

Description:
    KEYWORDS maps each word to the pattern that finds it and to one short explanation.
    A pattern may skip a word followed by a colon, because that line already explains it.
    The timings decide how long the mouse must rest before an explanation opens.
"""

from __future__ import annotations

from aog.systems.constants import BLEED_MAX_STACKS, HEX_DAMAGE_PCT

LINGER_MS = 600
FORGET_MS = 250
MAX_WORDS = 3
WORD_WIDTH = 280

KEYWORDS: dict[str, tuple[str, str]] = {
    "Bleed": (
        r"bleed(s|ing)?",
        f"Hurts every turn. More hits add stacks, up to {BLEED_MAX_STACKS}.",
    ),
    "Burn": (r"burn(s|ing)?", "Fire that hurts every turn until it goes out."),
    "Poison": (r"poison(s|ed|ing)?|venom", "Hurts every turn. Repeated doses can add up."),
    "Slowed": (r"slow(s|ed|ing|(?=:))", "Acts less often for a few turns."),
    "Frozen": (r"freez(e|es|ing)|frozen", "Cannot act until it thaws."),
    "Rooted": (r"root(s|ed|(?=:))", "Cannot walk, but can still attack."),
    "Stunned": (r"stun(s|ned|ning)?", "Loses its next turns."),
    "Hexed": (r"hex(ed|es)?", f"Takes {HEX_DAMAGE_PCT}% more damage from everything."),
    "Thorns": (r"thorns(?!:)", "Hurts anything that hits you in melee, whatever its Defense."),
    "Lifesteal": (r"lifesteal(?!:)", "Heals you for a part of the damage you deal."),
    "Backstab": (
        r"backstabs?",
        "A hit on an enemy that has not noticed you. It deals far more damage.",
    ),
    "Crit": (r"crits?|critical", "A lucky hit that deals much more damage."),
    "Dodge": (r"dodge", "Chance to avoid a melee attack. Arrows and spells ignore it."),
    "Block": (
        r"blocks?",
        "Chance for a shield to stop a melee attack or an arrow. Spells ignore it.",
    ),
    "Stealth": (r"stealth", "The higher it is, the later enemies notice you."),
    "Swing time": (r"swing time", "How long one attack takes. Under 100% is faster than normal."),
    "Draw time": (r"draw time", "How long one shot takes. Under 100% is faster than normal."),
}

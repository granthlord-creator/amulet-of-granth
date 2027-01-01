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

from aog.content import modifier_keys as mk
from aog.content.constants import STAT_NAMES
from aog.systems.constants import (
    BUFF_BONUSES,
    GUARD_BUFFS,
    HASTE_SPEED,
    MIGHT_DAMAGE,
    OPENING_BLOW_PCT,
    RAMPAGE_DEFENSE,
    SLOTH_SPEED,
    STONESKIN_DEFENSE,
)
from aog.systems.traits.modifiers import Modifiers

TEXTS: dict[str, str] = {
    "haste": f"+{HASTE_SPEED} Speed.",
    "sloth": f"-{SLOTH_SPEED} Speed.",
    "rooted": "You can't walk.",
    "might": f"+{MIGHT_DAMAGE} weapon damage.",
    "stoneskin": f"+{STONESKIN_DEFENSE} Defense.",
    "rampage": (
        f"Fury counts double and kills make your next action free. -{RAMPAGE_DEFENSE} Defense, "
        "no scrolls, no healing over time."
    ),
    "shrug_off": "Slows, stuns, roots and poison don't work on you.",
    "shield_of_faith": "Arrows and spells can't enter your Holy Ground.",
    "absorb": "The next enemy spell or arrow does nothing and gives you mana.",
    "light_feet": "+5 Speed.",
    "skirmish": "Your next shot takes half the time.",
    "skirmish_rest": "No quick shot for now.",
    "share_wounds": "Cursed enemies take half of the damage meant for you.",
    "mutagen": "Your Intelligence makes your melee hits harder.",
    "crane_step": "Your next step or hit takes no time.",
    "free_move": "Your next step or attack takes no time.",
    "opening_blow": (
        f"Your next hit deals {OPENING_BLOW_PCT}% more. With Follow-Up, the next two."
    ),
    "flowing_water": "The first attack each turn turns back on your enemies.",
    "keen_moment": "Your next hit is a crit.",
    "stone_stance": f"You take {GUARD_BUFFS['stone_stance']}% less damage until you act.",
    "vengeful": "Your next blow or shot hits harder.",
    "slippery": "Your next step takes no time.",
    "dug_in": "The next melee hit hurts less.",
    "springing": "Your next step takes no time.",
    "steady_aim": "Your next shot hits harder.",
    "riposte": "Your next sword hit takes no time.",
    "quick_feet": "Your next step takes half the time.",
    "fist_step": "Your next step takes no time.",
    "vaulting": "Your next step takes no time.",
    "ringing": "Your next hit deals 40% more.",
    "focus": "Your next magic is stronger. Walking breaks it.",
    "studious": "Your next spell costs less.",
    "impatient": "Your next hit deals half damage.",
    "hidden": "Enemies can't notice you until you hit something.",
    "duel": "Only your opponent fights you. You can't hit anybody else.",
    "temper": "Every blow you take gives you 3 Defense, up to 15.",
    "supper": "You heal every turn.",
    "lent": "Your next action takes no time.",
    "owed": "When this runs out, you stand still for a turn.",
    "belled": "Your steps wake everybody near you.",
    "overfed": "Nothing can heal you.",
    "dimmed": "You see 3 tiles less far.",
    "mixed_up": "Two of your abilities have traded places.",
    "unhealed": "All healing is halved.",
    "apron": "When this runs out, half of your healing potion heals you again.",
    "ovation": "Nothing can stun, root, slow or push you.",
    "dawn": "You see everything, and the undead in sight burn. Everything sees you too.",
    "first_spell": "Nothing you use has to recharge.",
    "brace": f"You take {GUARD_BUFFS['brace']}% less damage.",
    "brace_firm": (
        f"You take {GUARD_BUFFS['brace_firm']}% less damage, "
        "and nothing can push, pull or stun you."
    ),
    "erased_wounds": "Fury still counts the wounds that you rewound.",
    "ambush": "Your next hit counts as a backstab.",
    "poisoned_blade": (
        "Your next melee hit poisons. It hurts more with every step the enemy takes."
    ),
}


# Effects of worn traits, as strong as the trait that started them.
SCALED: dict[str, tuple[str, str]] = {
    "vengeful": (mk.VENGEFUL, "Your next blow or shot deals {}% more damage."),
    "dug_in": (mk.BRACED, "The next melee hit deals {}% less damage."),
    "steady_aim": (mk.STEADY, "Your next shot deals {}% more damage."),
    "studious": (mk.STUDIOUS, "Your next spell costs {}% less."),
}


class BuffText:
    @staticmethod
    def of(buff: str, mods: Modifiers | None = None) -> str:
        trait, text = SCALED.get(buff, ("", ""))
        if mods is not None and trait and mods.has(trait):
            return text.format(mods.get(trait))
        bonus = BUFF_BONUSES.get(buff)
        if bonus is None:
            return TEXTS.get(buff, "")
        parts = [f"{value:+d} {STAT_NAMES[stat]}" for stat, value in bonus.stats.items()]
        for value, unit in (
            (bonus.damage_pct, "% damage"),
            (bonus.spell_power, "% spell power"),
            (bonus.defense, " Defense"),
            (bonus.thorns, " thorns"),
            (bonus.lifesteal, "% lifesteal"),
            (bonus.regen, " regeneration"),
        ):
            if value:
                parts.append(f"{value:+d}{unit}")
        return ", ".join(parts) + "."

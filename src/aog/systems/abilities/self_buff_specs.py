"""
Classes or Structs:
    None (constants for self-buff abilities).

Purpose:
    This module lists the abilities that only give the hero a temporary effect.
    Each entry is a small record, so adding one needs no new class.
    What the effect does is decided by the rules that read the buff.

Description:
    SELF_BUFF_SPECS is a tuple of SelfBuffSpec records in no special order.
    AbilityRegistry turns each record into a SelfBuffAbility.
    Turns come from BUFFS, so the texts and the rules never disagree.
"""

from __future__ import annotations

from aog.systems.abilities.self_buff_spec import SelfBuffSpec

SELF_BUFF_SPECS: tuple[SelfBuffSpec, ...] = (
    SelfBuffSpec(
        "rampage",
        "Rampage",
        "Double Fury, and kills give free moves.",
        "Rampage: for 10 turns Fury counts double and every kill makes your next step or attack "
        "free, but you have 9 less Defense and can't read scrolls. It recharges once it ends",
        "rampage",
        "You go on a rampage!",
        "RA",
        (230, 70, 50),
        cooldown=30,
    ),
    SelfBuffSpec(
        "poisoned_blade",
        "Poisoned Blade",
        "Next hit poisons; steps make it worse.",
        "Poisoned Blade: your next melee hit poisons for 12 turns, "
        "and the poison hurts again with every step the enemy takes",
        "poisoned_blade",
        "You coat your blade in poison.",
        "PB",
        (120, 220, 90),
        cooldown=15,
    ),
    SelfBuffSpec(
        "flowing_water",
        "Flowing Water",
        "Turn attacks back for 3 turns.",
        "Flowing Water: for 3 turns, the first attack against you each turn "
        "hits another enemy or flies back",
        "flowing_water",
        "You move like water.",
        "FW",
        (110, 190, 235),
        cooldown=15,
    ),
)

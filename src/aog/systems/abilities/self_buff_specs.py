"""
Classes or Structs:
    None

Purpose:
    This module lists every buff ability in the game as data.
    Class abilities such as Rage and racial ones such as Mist Form live side by side here.
    Tuning a cooldown or a duration only needs a change in this table.

Description:
    SELF_BUFF_SPECS is a tuple of frozen SelfBuffSpec records.
    AbilityRegistry wraps each one in a SelfBuffAbility when the rules are built.
    Buff effects are applied elsewhere by the systems that read player buffs.
"""

from __future__ import annotations

from aog.systems.abilities.self_buff_spec import SelfBuffSpec

SELF_BUFF_SPECS: tuple[SelfBuffSpec, ...] = (
    SelfBuffSpec(
        "brace",
        "Brace",
        "Brace: take 40% less damage for 5 turns",
        "brace",
        "You set your feet and brace.",
        "BR",
        (190, 190, 210),
        cooldown=20,
    ),
    SelfBuffSpec(
        "rage",
        "Rage",
        "Rage: +50% damage, -9 defense, no scrolls or regeneration",
        "rage",
        "You fly into a rage!",
        "RG",
        (230, 70, 50),
        cooldown=30,
    ),
    SelfBuffSpec(
        "poisoned_blade",
        "Poisoned Blade",
        "Poisoned Blade: your hits poison for 12 turns",
        "poisoned_blade",
        "You coat your blades in poison.",
        "PB",
        (120, 220, 90),
        cooldown=25,
    ),
    SelfBuffSpec(
        "elven_grace",
        "Elven Grace",
        "Elven Grace: +20% dodge for 8 turns",
        "elven_grace",
        "You move with elven grace.",
        "EG",
        (180, 240, 200),
        cooldown=30,
    ),
    SelfBuffSpec(
        "iron_will",
        "Iron Will",
        "Iron Will: +12 defense and no poison for 10 turns",
        "iron_will",
        "Your will turns to iron.",
        "IW",
        (170, 170, 190),
        cooldown=30,
        cleanse=True,
    ),
    SelfBuffSpec(
        "bloodlust",
        "Bloodlust",
        "Bloodlust: +25% damage for 12 turns, each kill adds 3 more",
        "bloodlust",
        "You thirst for blood!",
        "BL",
        (200, 40, 40),
        cooldown=30,
    ),
    SelfBuffSpec(
        "mist_form",
        "Mist Form",
        "Mist Form: nothing can hit you for 3 turns",
        "mist",
        "Your body dissolves into mist.",
        "MF",
        (200, 200, 230),
        cooldown=35,
    ),
    SelfBuffSpec(
        "statue_form",
        "Statue Form",
        "Statue Form: untouchable stone for 3 turns, can't act",
        "statue",
        "You turn to stone.",
        "SF",
        (150, 150, 160),
        cooldown=30,
        time_turns=3,
        cleanse=True,
        channelled=True,
    ),
    SelfBuffSpec(
        "borrowed_moment",
        "Borrowed Moment",
        "Borrowed Moment: haste for 8 turns, once per floor",
        "haste",
        "You borrow a moment from tomorrow.",
        "BM",
        (120, 210, 255),
        per_floor=1,
        turns=8,
    ),
)

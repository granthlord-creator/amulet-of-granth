"""
Classes or Structs:
    SoundCue: Names every sound effect the game can play.

Purpose:
    This module gives each sound effect a stable name that feedback code can ask for.
    Gameplay observers say what happened, such as a blade hit, and never touch raw audio.
    The recipe registry uses the same names to know which sounds to synthesize.

Description:
    SoundCue is a plain Enum whose values double as seeds for each cue's random variants.
    The members are grouped by theme: weapon impacts, bodies, items, magic and time.
    Members are immutable, so render jobs on worker threads can use them as dictionary keys.
"""

from __future__ import annotations

from enum import Enum


class SoundCue(Enum):
    HIT_BLADE = "hit_blade"
    HIT_BLUNT = "hit_blunt"
    HIT_AXE = "hit_axe"
    HIT_BITE = "hit_bite"
    HIT_BONE = "hit_bone"
    HIT_SPECTRAL = "hit_spectral"
    CRIT_GORE = "crit_gore"
    HURT_MAIL = "hurt_mail"
    HURT_LEATHER = "hurt_leather"
    MISS = "miss"
    DODGE = "dodge"
    CLEAVE = "cleave"
    DEATH_BODY = "death_body"
    DEATH_BONES = "death_bones"
    DEATH_SPECTRAL = "death_spectral"
    PLAYER_DEATH = "player_death"
    POISON_TICK = "poison_tick"
    BLEED_TICK = "bleed_tick"
    THORNS = "thorns"
    STATUS_BAD = "status_bad"
    STATUS_BUFF = "status_buff"
    HEAL = "heal"
    NOTICE = "notice"
    PICKUP = "pickup"
    LOOT_DROP = "loot_drop"
    EQUIP_WEAPON = "equip_weapon"
    EQUIP_ARMOR = "equip_armor"
    POTION = "potion"
    SCROLL = "scroll"
    ENCHANT = "enchant"
    IDENTIFY = "identify"
    ELEMENT_PROC = "element_proc"
    LEVEL_UP = "level_up"
    VICTORY = "victory"
    REWIND = "rewind"
    TELEPORT = "teleport"
    SHRIEK = "shriek"
    FOG = "fog"
    STAIRS = "stairs"

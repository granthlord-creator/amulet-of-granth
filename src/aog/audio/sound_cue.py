"""
Classes or Structs:
    SoundCue: Names every sound effect the game can play.

Purpose:
    This module gives each sound effect a stable name that feedback code can ask for.
    Gameplay observers say what happened, such as a blade hit, and never touch raw audio.
    The recipe registry uses the same names to know which sounds to synthesize.

Description:
    SoundCue is a plain Enum whose values double as seeds for each cue's random variants.
    The members are grouped by theme: impacts, bodies, items, magic, handling and interface.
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
    REMAINS_SWELL = "remains_swell"
    REMAINS_BURST = "remains_burst"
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
    TAKE_BLADE = "take_blade"
    DROP_BLADE = "drop_blade"
    TAKE_BLUNT = "take_blunt"
    DROP_BLUNT = "drop_blunt"
    TAKE_AXE = "take_axe"
    DROP_AXE = "drop_axe"
    DRAW_BOW = "draw_bow"
    LOOSE_BOW = "loose_bow"
    TAKE_BOW = "take_bow"
    DROP_BOW = "drop_bow"
    TAKE_AMMO = "take_ammo"
    DROP_AMMO = "drop_ammo"
    TAKE_POTION = "take_potion"
    DROP_POTION = "drop_potion"
    TAKE_PAPER = "take_paper"
    DROP_PAPER = "drop_paper"
    TAKE_BOOK = "take_book"
    DROP_BOOK = "drop_book"
    TAKE_METAL = "take_metal"
    DROP_METAL = "drop_metal"
    TAKE_CLOTH = "take_cloth"
    DROP_CLOTH = "drop_cloth"
    TAKE_TRINKET = "take_trinket"
    DROP_TRINKET = "drop_trinket"
    HANDBELL = "handbell"
    GREAT_BELL = "great_bell"
    UI_MOVE = "ui_move"
    UI_PRESS = "ui_press"
    UI_BACK = "ui_back"
    UI_DENIED = "ui_denied"

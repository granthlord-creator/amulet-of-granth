"""
Classes or Structs:
    None

Purpose:
    This module says what each weapon, monster and armour sounds like.
    Keeping the mapping in data makes it easy to give a new monster or weapon its own voice.
    Keyword rules mean weapons added later still get a sensible sound with no extra work.

Description:
    WEAPON_KEYWORDS matches parts of a weapon's key, such as axe or mace, to an impact cue.
    MONSTER_ATTACKS, MONSTER_BODIES and MONSTER_DEATHS are keyed by monster template key.
    METAL_ARMOR lists the body armour bases that jingle like mail when struck.
"""

from __future__ import annotations

from aog.audio.sound_cue import SoundCue

WEAPON_KEYWORDS: tuple[tuple[str, SoundCue], ...] = (
    ("axe", SoundCue.HIT_AXE),
    ("mace", SoundCue.HIT_BLUNT),
    ("hammer", SoundCue.HIT_BLUNT),
    ("club", SoundCue.HIT_BLUNT),
)
DEFAULT_WEAPON = SoundCue.HIT_BLADE
UNARMED = SoundCue.HIT_BLUNT

MONSTER_ATTACKS: dict[str, SoundCue] = {
    "rat": SoundCue.HIT_BITE,
    "dog": SoundCue.HIT_BITE,
    "wolf": SoundCue.HIT_BITE,
    "deathadder": SoundCue.HIT_BITE,
    "goblin": SoundCue.HIT_BLADE,
    "cultist": SoundCue.HIT_BLADE,
    "skeleton": SoundCue.HIT_BLADE,
    "hunter": SoundCue.HIT_AXE,
    "goblin_shieldbearer": SoundCue.HIT_BLUNT,
    "goblin_pickpocket": SoundCue.HIT_BLADE,
    "orc": SoundCue.HIT_AXE,
    "orc_drummer": SoundCue.HIT_BLUNT,
    "troll": SoundCue.HIT_BLUNT,
    "cave_bat": SoundCue.HIT_BITE,
    "slime": SoundCue.HIT_BLUNT,
    "small_slime": SoundCue.HIT_BLUNT,
    "goblin_bomber": SoundCue.HIT_BLADE,
    "goblin_shaman": SoundCue.HIT_BLUNT,
    "orc_chainman": SoundCue.HIT_BLUNT,
    "grumhold": SoundCue.HIT_BLUNT,
    "orc_reaver": SoundCue.HIT_AXE,
    "bone_knight": SoundCue.HIT_BLADE,
    "ogre": SoundCue.HIT_BLUNT,
    "bone_pile": SoundCue.HIT_BONE,
    "frost_wraith": SoundCue.HIT_SPECTRAL,
    "goblin_archer": SoundCue.HIT_BLADE,
    "bog_witch": SoundCue.HIT_BLUNT,
    "pyromancer": SoundCue.HIT_BLADE,
    "frost_shaman": SoundCue.HIT_BLUNT,
    "storm_caller": SoundCue.HIT_BLUNT,
    "skeleton_archer": SoundCue.HIT_BLADE,
    "bone_priest": SoundCue.HIT_BLUNT,
    "ghoul": SoundCue.HIT_BITE,
    "undead_wolf": SoundCue.HIT_BITE,
    "crypt_guardian": SoundCue.HIT_BLUNT,
    "grave_robber": SoundCue.HIT_AXE,
    "raised_orc": SoundCue.HIT_AXE,
    "raised_troll": SoundCue.HIT_BLUNT,
    "queen_ossaria": SoundCue.HIT_BLADE,
    "orc_netter": SoundCue.HIT_BLUNT,
    "cave_spider": SoundCue.HIT_BITE,
    "mourner": SoundCue.HIT_SPECTRAL,
    "bone_collector": SoundCue.HIT_BLUNT,
    "grave_twin": SoundCue.HIT_BLADE,
}
MONSTER_BODIES: dict[str, SoundCue] = {
    "skeleton": SoundCue.HIT_BONE,
    "bone_knight": SoundCue.HIT_BONE,
    "bone_pile": SoundCue.HIT_BONE,
    "frost_wraith": SoundCue.HIT_SPECTRAL,
    "skeleton_archer": SoundCue.HIT_BONE,
    "bone_priest": SoundCue.HIT_BONE,
    "undead_wolf": SoundCue.HIT_BONE,
    "crypt_guardian": SoundCue.HIT_BLUNT,
    "queen_ossaria": SoundCue.HIT_BONE,
    "mourner": SoundCue.HIT_SPECTRAL,
    "grave_twin": SoundCue.HIT_BONE,
}
MONSTER_DEATHS: dict[str, SoundCue] = {
    "skeleton": SoundCue.DEATH_BONES,
    "bone_knight": SoundCue.DEATH_BONES,
    "bone_pile": SoundCue.DEATH_BONES,
    "frost_wraith": SoundCue.DEATH_SPECTRAL,
    "skeleton_archer": SoundCue.DEATH_BONES,
    "bone_priest": SoundCue.DEATH_BONES,
    "undead_wolf": SoundCue.DEATH_BONES,
    "queen_ossaria": SoundCue.DEATH_SPECTRAL,
    "mourner": SoundCue.DEATH_SPECTRAL,
    "grave_twin": SoundCue.DEATH_BONES,
}
METAL_ARMOR = ("chainmail", "plate")

WEAPON_VOLUME = 1.0
MATERIAL_VOLUME = 0.6
ARMOR_VOLUME = 0.55
CRIT_VOLUME = 0.8

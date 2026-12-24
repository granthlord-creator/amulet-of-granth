"""
Classes or Structs:
    HitSoundSelector: Works out which layered cues a blow or a death should make.

Purpose:
    This module chooses the sound of a hit from who struck whom and with what.
    A mace on a skeleton, a rat bite on mail and a sword through a goblin all sound different.
    Keeping the choice here keeps the combat feedback class short and easy to read.

Description:
    HitSoundSelector is a Strategy that returns a list of (cue, volume) layers to play together.
    The player's weapon comes from the main-hand slot, and monsters use their template key.
    Material layers are added for the defender's body or the player's armour.
"""

from __future__ import annotations

from aog.audio.feedback.constants import (
    ARMOR_VOLUME,
    CRIT_VOLUME,
    DEFAULT_WEAPON,
    MATERIAL_VOLUME,
    METAL_ARMOR,
    MONSTER_ATTACKS,
    MONSTER_BODIES,
    MONSTER_DEATHS,
    UNARMED,
    WEAPON_KEYWORDS,
    WEAPON_VOLUME,
)
from aog.audio.sound_cue import SoundCue
from aog.core.item_key import ItemKey
from aog.ecs.entity import Entity

Layer = tuple[SoundCue, float]


class HitSoundSelector:
    def hit_layers(self, attacker: Entity, defender: Entity, crit: bool) -> list[Layer]:
        layers: list[Layer] = [(self.weapon_cue(attacker), WEAPON_VOLUME)]
        body = self.body_cue(defender)
        if body is not None:
            layers.append((body, MATERIAL_VOLUME))
        if defender.is_player:
            layers.append((self.armor_cue(defender), ARMOR_VOLUME))
        if crit and body is None:
            layers.append((SoundCue.CRIT_GORE, CRIT_VOLUME))
        return layers

    @staticmethod
    def weapon_cue(attacker: Entity) -> SoundCue:
        if attacker.monster is not None:
            return MONSTER_ATTACKS.get(attacker.monster.kind, DEFAULT_WEAPON)
        weapon = attacker.equipment.get("hand1") if attacker.equipment else None
        if weapon is None:
            return UNARMED
        base = ItemKey.base_of(weapon)
        for keyword, cue in WEAPON_KEYWORDS:
            if keyword in base:
                return cue
        return DEFAULT_WEAPON

    @staticmethod
    def body_cue(defender: Entity) -> SoundCue | None:
        if defender.monster is None:
            return None
        return MONSTER_BODIES.get(defender.monster.kind)

    @staticmethod
    def armor_cue(defender: Entity) -> SoundCue:
        armor = defender.equipment.get("armor") if defender.equipment else None
        if armor is not None and ItemKey.base_of(armor).endswith(METAL_ARMOR):
            return SoundCue.HURT_MAIL
        return SoundCue.HURT_LEATHER

    @staticmethod
    def death_cue(entity: Entity) -> SoundCue:
        if entity.monster is None:
            return SoundCue.PLAYER_DEATH
        return MONSTER_DEATHS.get(entity.monster.kind, SoundCue.DEATH_BODY)

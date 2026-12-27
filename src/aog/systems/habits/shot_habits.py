"""
Classes or Structs:
    ShotHabits: What bows and crossbows add to a normal shot.

Purpose:
    This module makes every launcher worth a different plan.
    Longbows open the fight, hunting bows sharpen special arrows and heavy bolts go through.
    A light crossbow keeps enemies away instead.

Description:
    ShotHabits is a stateless rule Strategy used by RangedSystem and the ranged hit resolver.
    A missile carries its numbers in its data, so changing weapons in flight changes nothing.
    Shots of abilities carry none of them.
"""

from __future__ import annotations

import math
from dataclasses import replace

from aog.content import modifier_keys as mk
from aog.content.item_template import ItemTemplate
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.systems.traits.modifiers import Modifiers

REPEL_TRICK = "repel"
CARRIED = (
    mk.FIRST_SHOT,
    mk.KEEN_EYED,
    mk.SKEWER,
    mk.ARROWCRAFT,
    mk.THOROUGH,
    mk.REPEL,
    mk.RUDE,
)


class ShotHabits:
    @staticmethod
    def data(mods: Modifiers) -> dict[str, int | str]:
        """What a normal shot has to remember in flight."""
        carried: dict[str, int | str] = {key: mods.get(key) for key in CARRIED if mods.has(key)}
        return carried | {"trick": REPEL_TRICK} if mods.has(mk.REPEL) else carried

    @classmethod
    def factor(cls, projectile: Projectile, target: Entity) -> float:
        factor, data = 1.0, projectile.data
        healthy = int(data.get(mk.KEEN_EYED, 100))
        if target.health.hp * 100 >= target.health.base_max_hp * healthy:
            factor += int(data.get(mk.FIRST_SHOT, 0)) / 100
        passed = max(0, len(projectile.hit_eids) - 1)
        return factor * (int(data.get(mk.SKEWER, 100)) / 100) ** passed

    @staticmethod
    def sharpen(ammo: ItemTemplate, projectile: Projectile) -> ItemTemplate:
        """Special ammunition with stronger effects from a hunting bow."""
        craft = int(projectile.data.get(mk.ARROWCRAFT, 0))
        if not craft or not ammo.ammo_effect:
            return ammo
        return replace(ammo, effect_power=math.ceil(ammo.effect_power * (100 + craft) / 100))

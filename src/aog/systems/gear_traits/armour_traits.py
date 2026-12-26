"""
Classes or Structs:
    ArmourTraits: How armour, helmet and boot traits protect a hero.

Purpose:
    This module covers the traits that help when things go wrong.
    Stubborn holds out at low health, and Watchful takes the edge off an ambush.
    Clear-headed and Sure-footed shorten or stop what enemies do to a hero's body.

Description:
    ArmourTraits is a stateless rule Strategy over modifiers and the StatusComponent.
    Enemies the hero has seen are remembered by floor and number, only while Watchful is worn.
    The memory is plain text in a set, so it is copied, saved and rewound with the world.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.gear_traits.constants import LOW_PART
from aog.systems.traits.modifiers import Modifiers


class ArmourTraits:
    @staticmethod
    def stubborn(mods: Modifiers, hp: int, max_hp: int, defense: int) -> int:
        """Extra Defense of a badly hurt hero."""
        if defense <= 0 or hp * LOW_PART >= max_hp:
            return 0
        return defense * mods.get(mk.STUBBORN) // 100

    @staticmethod
    def lasting(mods: Modifiers, turns: int) -> int:
        """Turns a slow or freeze really lasts, rounded up."""
        return -(-turns * (100 - mods.get(mk.CLEAR_HEADED)) // 100)

    @classmethod
    def look_around(cls, world: World, player: Entity, mods: Modifiers) -> None:
        """Remember every enemy in sight, so only strangers count as unseen."""
        if mods.has(mk.WATCHFUL):
            player.status.met |= {cls._mark(world, m) for m in world.monsters() if world.spotted(m)}

    @classmethod
    def wary(
        cls, world: World, player: Entity, attacker: Entity, damage: int, mods: Modifiers
    ) -> int:
        if damage <= 0 or not mods.has(mk.WATCHFUL):
            return damage
        mark = cls._mark(world, attacker)
        if mark in player.status.met:
            return damage
        player.status.met.add(mark)
        return max(1, damage * (100 - mods.get(mk.WATCHFUL)) // 100)

    @staticmethod
    def _mark(world: World, monster: Entity) -> str:
        return f"{world.floor}:{monster.eid}"

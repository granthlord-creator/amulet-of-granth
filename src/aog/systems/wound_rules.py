"""
Classes or Structs:
    WoundRules: Writes the hero's wounds into the WoundBook.

Purpose:
    This module gives every rule that hurts the hero one short way to say so.
    Each of them knows who struck and with what, which nobody could find out later.
    An Echo's wounds are left out, because they don't bring the hero closer to death.

Description:
    WoundRules has only static methods, called right after the health was taken.
    Damage types are reduced to a few plain kinds, so storm and lightning are the same.
    Infect notes who caused a lingering status, and tick looks that name up again.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.ecs.wound import Wound

PHYSICAL = "physical"
ATTACK = "Attack"
YOURSELF = "Yourself"
KINDS = {
    "": PHYSICAL,
    "storm": "lightning",
    "burn": "fire",
    "venom": "poison",
    "poison_dot": "poison",
    "blade_poison": "poison",
    "rot": "poison",
    "acid": "poison",
    "bleed": "blood",
    "rend": "blood",
    "earth": PHYSICAL,
}
TICK_NAMES = {"fire": "Burning", "poison": "Poison", "blood": "Bleeding", "frost": "Cold"}


class WoundRules:
    @staticmethod
    def note(
        world: World,
        victim: Entity,
        amount: int,
        attacker: Entity | None,
        cause: str = ATTACK,
        kind: str = PHYSICAL,
        crit: bool = False,
    ) -> None:
        """Remember a hit; call it after the health was taken."""
        if victim is not world.hero or amount <= 0:
            return
        source, sprite = WoundRules._name(attacker)
        before, kind = victim.health.hp + amount, KINDS.get(kind, kind)
        wound = Wound(world.turn, source, cause, kind, amount, before, crit, sprite=sprite)
        world.wounds.add(wound)

    @staticmethod
    def infect(world: World, victim: Entity, status: str, attacker: Entity | None) -> None:
        """Remember who made the hero burn, bleed or suffer from poison."""
        if victim is world.hero:
            world.wounds.carriers[status] = WoundRules._name(attacker)

    @staticmethod
    def tick(world: World, victim: Entity, amount: int, status: str) -> None:
        """Remember damage from something that lingers."""
        if victim is not world.hero or amount <= 0:
            return
        kind = KINDS.get(status, status)
        source, sprite = world.wounds.carriers.get(status, ("", ""))
        cause = TICK_NAMES.get(kind, status.replace("_", " ").capitalize())
        before = victim.health.hp + amount
        wound = Wound(
            world.turn, source, cause, kind, amount, before, tick=True, sprite=sprite
        )
        world.wounds.add(wound)

    @staticmethod
    def _name(attacker: Entity | None) -> tuple[str, str]:
        if attacker is None:
            return "", ""
        if attacker.monster is None:
            return YOURSELF, ""
        return attacker.name, attacker.monster.kind

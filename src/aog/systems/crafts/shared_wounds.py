"""
Classes or Structs:
    SharedWounds: Lets cursed enemies take a part of the damage meant for the hero.

Purpose:
    This module turns the Blood Warlock's curses into armour for a few turns.
    Half of every blow, arrow and spell goes to the cursed enemies instead.
    Only a quarter of a boss's damage does, or it would beat itself to death.

Description:
    The split method works out what is left for the hero and what the others take.
    The settle method hurts the others, and callers use it once the blow is completely over.
    The passed damage is shared out evenly, so a crowd never multiplies it.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.crafts.constants import (
    BLOOD_CURSE,
    SHARE_WOUNDS,
    WOUND_SHARE_BOSS_PCT,
    WOUND_SHARE_PCT,
)
from aog.systems.death_system import DeathSystem


class SharedWounds:
    def __init__(self, death: DeathSystem) -> None:
        self._death = death

    @staticmethod
    def _cursed(world: World) -> list[Entity]:
        cursed = [m for m in world.monsters() if BLOOD_CURSE in m.status.dots]
        return sorted(cursed, key=lambda m: m.eid)

    @classmethod
    def split(
        cls, world: World, player: Entity, attacker: Entity, damage: int
    ) -> tuple[int, int]:
        """The damage left for the hero, and the damage that cursed enemies take."""
        if SHARE_WOUNDS not in player.status.buffs or player.is_echo or damage <= 0:
            return damage, 0
        if not cls._cursed(world):
            return damage, 0
        share = WOUND_SHARE_BOSS_PCT if BossRules.is_boss(attacker) else WOUND_SHARE_PCT
        passed = damage * share // 100
        return damage - passed, passed

    def settle(self, world: World, passed: int, events: list[BaseEvent]) -> None:
        cursed = self._cursed(world)
        if passed <= 0 or not cursed:
            return
        each, rest = divmod(passed, len(cursed))
        for index, victim in enumerate(cursed):
            pain = each + (1 if index < rest else 0)
            if pain <= 0 or not victim.alive:
                continue
            victim.health.hp -= pain
            events.append(DamageTickedEvent(victim.eid, pain, "blood"))
            if victim.health.hp <= 0:
                self._death.kill(world, victim, events)

"""
Classes or Structs:
    EncoreRules: Brings a beaten enemy back for a second show.

Purpose:
    This module knows who died a moment ago and lets them stand up again.
    Beating them again makes the abilities of the class ready, once in a fight.
    Nobody earns experience, loot or Favour from a repeat.

Description:
    EncoreRules reads the list of the fallen in the FaithComponent, which FaithSystem fills.
    The dead are still among the entities of the floor, so the same enemy comes back.
    The enemy counts as raised from then on, which closes every way to farm it.
"""

from __future__ import annotations

from aog.components.brain_component import BrainComponent
from aog.components.pastime_component import PastimeComponent
from aog.components.status_component import StatusComponent
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.faith.constants import ENCORE, ENCORE_TURNS
from aog.systems.traits.modifier_system import ModifierSystem

NOBODY = -1


class EncoreRules:
    def __init__(self, modifiers: ModifierSystem) -> None:
        self._modifiers = modifiers

    @staticmethod
    def fell(world: World, victim: Entity) -> None:
        """Remember a death for as long as the crowd would call for more."""
        faith = world.hero.faith
        if faith is None or BossRules.is_boss(victim):
            return
        recent = [(e, t) for e, t in faith.fallen if world.turn - t <= ENCORE_TURNS]
        faith.fallen = [*recent, (victim.eid, world.turn)]

    @staticmethod
    def waiting(world: World) -> list[Entity]:
        """Everyone who could take another bow, the latest first."""
        faith = world.hero.faith
        if faith is None:
            return []
        recent = [e for e, t in faith.fallen if world.turn - t <= ENCORE_TURNS]
        dead = {m.eid: m for m in world.entities[1:] if not m.alive}
        bodies = [dead[eid] for eid in reversed(recent) if eid in dead]
        return [b for b in bodies if world.blocker_at(*b.position.point) is None]

    @staticmethod
    def call(world: World, body: Entity, events: list[BaseEvent]) -> None:
        """Stand the enemy up with half of its health."""
        faith, monster = world.hero.faith, body.monster
        assert faith is not None and monster is not None
        body.alive, body.status = True, StatusComponent()
        body.health.hp = max(1, body.health.base_max_hp // 2)
        body.energy.energy = 0
        monster.raised, monster.remains, monster.carried, monster.purse = True, "", "", 0
        monster.brain, monster.pastime = BrainComponent(), PastimeComponent()
        body.awareness.notice(world.hero.position.point)
        faith.fallen = [entry for entry in faith.fallen if entry[0] != body.eid]
        faith.encore = body.eid
        events.append(StatusAppliedEvent(body.eid, ENCORE, 0))

    def beaten(self, world: World, victim: Entity) -> None:
        """Pay for the second show."""
        faith = world.hero.faith
        if faith is None or faith.encore != victim.eid:
            return
        faith.encore = NOBODY
        if faith.encore_paid:
            world.log("They have seen that one already.", heard=True)
            return
        faith.encore_paid = True
        for key in self._modifiers.class_ability_keys(world.hero):
            world.cooldowns[key] = 0
        world.log("The crowd goes wild! Your class abilities are ready.", heard=True)

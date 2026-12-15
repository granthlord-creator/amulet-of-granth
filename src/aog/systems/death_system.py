"""
Classes or Structs:
    DeathSystem: Handles an entity dying, with experience and loot for monster kills.

Purpose:
    This module decides what happens when health runs out.
    A dead player ends the run unless time is rewound, and a dead monster gives experience and maybe
    loot.
    Keeping it in one place means poison, thorns and blows all kill the same way.

Description:
    DeathSystem marks the entity dead and records an EntityDiedEvent.
    Monster kills grant experience scaled by depth through the ExperienceSystem.
    Drops roll first for gear and then for a consumable, using the world's random stream.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_died_event import EntityDiedEvent
from aog.events.loot_dropped_event import LootDroppedEvent
from aog.systems.constants import MONSTER_CONSUMABLE_CHANCE, MONSTER_DROP_CHANCE
from aog.systems.experience_system import ExperienceSystem
from aog.systems.loot_system import LootSystem


class DeathSystem(BaseSystem):
    def __init__(
        self, content: ContentRegistry, experience: ExperienceSystem, loot: LootSystem
    ) -> None:
        super().__init__(content)
        self._experience = experience
        self._loot = loot

    def kill(self, world: World, victim: Entity, events: list[BaseEvent]) -> None:
        victim.health.hp = 0
        victim.alive = False
        events.append(EntityDiedEvent(victim.eid))
        if victim.is_player:
            world.log("You have fallen...")
            return
        assert victim.monster is not None
        world.kills += 1
        world.log(f"The {victim.name} is slain!")
        template = self._content.monsters[victim.monster.kind]
        self._experience.gain(world, round(template.xp * (1 + 0.1 * (world.floor - 1))), events)
        self._roll_drop(world, victim, events)

    def _roll_drop(self, world: World, victim: Entity, events: list[BaseEvent]) -> None:
        factory = self._loot.factory
        if world.rng.random() < MONSTER_DROP_CHANCE:
            key = factory.random_gear(world.floor, world.rng)
        elif world.rng.random() < MONSTER_CONSUMABLE_CHANCE:
            key = factory.random_consumable(world.floor, world.rng)
        else:
            return
        x, y = victim.position.point
        if self._loot.drop_near(world, x, y, key):
            events.append(LootDroppedEvent(x, y))

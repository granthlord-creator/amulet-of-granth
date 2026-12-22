"""
Classes or Structs:
    HellfireAbility: Ashborn racial ability that burns every adjacent enemy.

Purpose:
    This module gives the demon-blooded a burst of fire for when they are surrounded.
    Every adjacent enemy takes fire damage that grows with level and Intelligence.
    It ignores armour, which makes it strong against heavily armoured skeletons.

Description:
    HellfireAbility implements the BaseAbility Strategy using CombatSystem.spell_hit.
    Targets are taken in entity id order so the result is the same on every replay.
    An ElementProcTriggeredEvent per target shows the flames.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.element_proc_triggered_event import ElementProcTriggeredEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.stats_system import StatsSystem

HELLFIRE_BASE = 3


class HellfireAbility(BaseAbility):
    key = "hellfire"
    display_name = "Hellfire"
    cooldown = 12
    description = "Hellfire: burn every adjacent enemy, ignoring armour"
    glyph = "HF"
    icon_color = (255, 110, 40)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if AbilityTargeting.adjacent(world, player) else "No enemy in reach"

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        assert player.progression is not None
        stats = self._stats.derive(player)
        damage = HELLFIRE_BASE + player.progression.level // 2 + stats.intelligence // 2
        world.log("Hellfire pours from your skin!")
        for monster in sorted(AbilityTargeting.adjacent(world, player), key=lambda m: m.eid):
            events.append(ElementProcTriggeredEvent(monster.eid, "fire"))
            self._combat.spell_hit(world, player, monster, damage, events)
        return self._stats.attack_time(player)

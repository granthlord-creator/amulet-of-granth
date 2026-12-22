"""
Classes or Structs:
    BombAbility: Alchemist ability that throws a poisonous bomb at the nearest visible enemy.

Purpose:
    This module gives the alchemist a ranged attack that hurts groups.
    The blast hits the target and every enemy next to it, and leaves them poisoned.
    Damage grows with Intelligence and with bomb bonuses from perks.

Description:
    BombAbility implements the BaseAbility Strategy using AbilityTargeting for the throw.
    Each enemy in the blast takes spell damage through CombatSystem and then poison stacks.
    Targets are taken in entity id order, so the outcome is the same on every replay.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.element_proc_triggered_event import ElementProcTriggeredEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.stats_system import StatsSystem

BOMB_RANGE = 7
BOMB_BASE = 8
BOMB_POISON = 2
BOMB_POISON_TURNS = 4


class BombAbility(BaseAbility):
    key = "bomb"
    display_name = "Bomb"
    cooldown = 6
    description = "Bomb: blast the nearest enemy and its neighbours, and poison them"
    glyph = "BO"
    icon_color = (150, 230, 90)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def unavailable(self, world: World, player: Entity) -> str | None:
        if AbilityTargeting.nearest_visible(world, player, BOMB_RANGE):
            return None
        return "No enemy in sight"

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        target = AbilityTargeting.nearest_visible(world, player, BOMB_RANGE)
        assert target is not None
        stats = self._stats.derive(player)
        damage = self._stats.ability_damage(player, BOMB_BASE + stats.mods.get(mk.BOMB_BONUS))
        blast = sorted(
            (m for m in world.monsters() if m.position.distance_to(target.position) <= 1),
            key=lambda m: m.eid,
        )
        world.log("You hurl a bubbling flask!")
        for monster in blast:
            events.append(ElementProcTriggeredEvent(monster.eid, "venom"))
            self._combat.spell_hit(world, player, monster, damage, events)
            if monster.alive:
                monster.status.poison += BOMB_POISON
                monster.status.poison_turns = BOMB_POISON_TURNS
        return self._stats.attack_time(player)

"""
Classes or Structs:
    WideSwing: Lets an Axe or Greataxe hit the enemies beside its target too.

Purpose:
    This module gives axes their own place next to swords.
    A sword is quicker against one enemy, and an axe is better against a group.
    Only normal attacks swing wide, because abilities have their own reach.

Description:
    WideSwing is stateless and is called by MoveCommand in place of a plain attack.
    The enemies are chosen before the blow, since the target may die or split.
    They must stand next to both the hero and the target.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.combat_system import CombatSystem


class WideSwing:
    @staticmethod
    def strike(
        combat: CombatSystem,
        world: World,
        player: Entity,
        target: Entity,
        events: list[BaseEvent],
        power: float,
    ) -> None:
        """Hit the target, and then whoever stands beside it with a share of the damage."""
        share = combat.traits(player).get(mk.WIDE_SWING)
        beside = [
            m
            for m in world.monsters()
            if share
            and m is not target
            and m.position.distance_to(player.position) <= 1
            and m.position.distance_to(target.position) <= 1
        ]
        combat.player_attack(world, player, target, events, multiplier=power)
        for monster in sorted(beside, key=lambda m: m.eid):
            if monster.alive:
                combat.player_attack(
                    world, player, monster, events, multiplier=power * share / 100
                )

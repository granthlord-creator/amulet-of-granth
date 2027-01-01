"""
Classes or Structs:
    ThiefBehaviour: Steals gold or one item and runs for the stairs.

Purpose:
    This module gives the player a chase instead of another fight to the death.
    A thief never touches worn gear, and killing it always returns the loot.
    With nowhere to run it turns and fights like a cornered animal.

Description:
    ThiefBehaviour is a Strategy that strikes through CombatSystem, so dodging also stops a theft.
    The stolen key is kept in the MonsterComponent, where rewinds and the death rules find it.
    It runs along a PathFinder route around the player and leaves through the EscapeSystem.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.flee_ai import FleeAi
from aog.ai.path_finder import PathFinder
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.combat_system import CombatSystem
from aog.systems.escape_system import EscapeSystem
from aog.systems.item_naming_system import ItemNamingSystem
from aog.systems.item_stacks import ItemStacks
from aog.systems.trade.gold_system import GoldSystem


class ThiefBehaviour(BaseBehaviour):
    def __init__(self, combat: CombatSystem, gold: GoldSystem) -> None:
        self._combat = combat
        self._gold = gold

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        assert monster.monster is not None
        if monster.monster.laden:
            return self._run(world, monster, events)
        player = world.player
        if player.is_echo or monster.position.distance_to(player.position) > 1:
            return False
        before = len(events)
        self._combat.monster_attack(world, monster, player, events)
        hit = any(
            isinstance(e, AttackHitEvent) and e.attacker == monster.eid and e.damage > 0
            for e in events[before:]
        )
        if hit and monster.alive and player.alive:
            if self._gold.steal(world, monster, events):
                events.append(StatusAppliedEvent(monster.eid, "stolen", 0))
            else:
                self._steal(world, monster, player, events)
        return True

    @staticmethod
    def _steal(world: World, monster: Entity, player: Entity, events: list[BaseEvent]) -> None:
        assert monster.monster is not None and player.inventory is not None
        cells = player.inventory.cells
        full = [index for index, key in enumerate(cells) if key]
        if not full:
            return
        index = world.rng.choice(full)
        key = cells[index]
        assert key is not None
        key, cells[index] = ItemStacks(world.content).split(key)
        monster.monster.carried = key
        name = ItemNamingSystem(world.content).name(world, key)
        world.log(f"The {monster.name} steals your {name}!")
        events += [InventoryChangedEvent(), StatusAppliedEvent(monster.eid, "stolen", 0)]

    @staticmethod
    def _run(world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        stairs, position = EscapeSystem.exit_of(world), monster.position
        if stairs is None:
            return False
        if position.point == stairs:
            EscapeSystem.leave(world, monster, events)
            return True
        others = [e.position.point for e in (*world.party(), *world.monsters())]
        others = [p for p in others if p != position.point]
        path = PathFinder.path(world.game_map.walkable, position.point, stairs, others)
        if not path:
            return FleeAi.try_flee(world, monster, events)
        events.append(EntityMovedEvent(monster.eid, position.x, position.y))
        position.move_to(*path[0])
        return True

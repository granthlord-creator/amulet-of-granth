"""
Classes or Structs:
    LastGifts: Gives the chosen what their god keeps for the worst moment.

Purpose:
    This module carries the last gifts that work by themselves.
    Each of them works once per floor and waits for its own kind of trouble.
    Gifts that the hero starts by hand are ordinary abilities and live elsewhere.

Description:
    LastGifts is stateless and marks a used gift in the counters of the floor.
    FaithSystem asks after every action, DeathSystem before every death and GodTurns every turn.
    Each gift announces itself with a StatusAppliedEvent that carries its picture.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.faith import constants as c
from aog.systems.traits.modifiers import Modifiers

HOLDS = ("sloth", "rooted")


class LastGifts:
    @staticmethod
    def _take(world: World, mods: Modifiers, gift: str) -> bool:
        """Use up a gift for this floor; False when it is missing or already gone."""
        if not mods.has(gift) or world.floor_counters.get(gift):
            return False
        world.floor_counters[gift] = 1
        return True

    @classmethod
    def unwitnessed(cls, world: World, mods: Modifiers, events: list[BaseEvent]) -> None:
        """Nobody who saw the hero is alive to tell."""
        if any(m.awareness.aware for m in world.monsters()):
            return
        if cls._take(world, mods, mk.UNWITNESSED):
            world.hero.status.buffs["hidden"] = c.UNWITNESSED_TURNS
            cls._show(world, c.UNWITNESSED, c.UNWITNESSED_TURNS, events)
            world.log("Nobody is left who saw you. A door closes, and you are behind it.")

    @classmethod
    def second_helping(
        cls, world: World, mods: Modifiers, most: int, events: list[BaseEvent]
    ) -> None:
        hp = world.hero.health.hp
        if not 0 < hp * c.HELPING_PART < most or not cls._take(world, mods, mk.SECOND_HELPING):
            return
        world.hero.status.buffs[c.SUPPER] = c.SUPPER_TURNS
        cls._show(world, c.SUPPER, c.SUPPER_TURNS, events)
        world.log("Veshka pushes a second plate in front of you. Eat.", heard=True)

    @classmethod
    def ovation(
        cls, world: World, mods: Modifiers, foes: int, events: list[BaseEvent]
    ) -> None:
        if foes < c.OVATION_FOES or not cls._take(world, mods, mk.OVATION):
            return
        hero = world.hero
        assert hero.inventory is not None
        for hold in HOLDS:
            hero.status.buffs.pop(hold, None)
        hero.status.buffs[c.OVATION] = c.OVATION_TURNS
        cls._show(world, c.OVATION, c.OVATION_TURNS, events)
        gift, cells = world.rng.choice(c.OVATION_GIFTS), hero.inventory.cells
        if None in cells:
            cells[cells.index(None)] = gift
        else:
            world.floor_items.setdefault(hero.position.point, gift)
        world.log("The crowd is on its feet! Somebody throws you a potion.", heard=True)

    @classmethod
    def one_more_scar(
        cls, world: World, hero: Entity, mods: Modifiers, events: list[BaseEvent]
    ) -> bool:
        """Whether a killing blow leaves the hero with one health."""
        if BossRules.fighting(world) or not cls._take(world, mods, mk.ONE_MORE_SCAR):
            return False
        hero.health.hp = 1
        cls._show(world, c.ONE_MORE_SCAR, 0, events)
        world.log('Ulla: "Oh, that\'s the best one yet. Up you get."', heard=True)
        return True

    @staticmethod
    def _show(world: World, key: str, turns: int, events: list[BaseEvent]) -> None:
        events.append(StatusAppliedEvent(world.hero.eid, key, turns))

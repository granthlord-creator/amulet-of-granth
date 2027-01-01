"""
Classes or Structs:
    Pledge: Judges a whole floor at the moment the hero takes its stairs.

Purpose:
    This module answers what the gods think of how somebody left a floor.
    Every floor counts only once, so walking up and down earns nothing.
    It also gives back what an angry god has borrowed.

Description:
    Pledge is used by FaithSystem when the stairs are taken and after the arrival.
    Each question is one line in a list of deeds and conditions.
    The ledger picks out the one or two that the hero's god cares about.
"""

from __future__ import annotations

from aog.content.constants import SLEEPING
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.faith import constants as c
from aog.systems.faith.favour_ledger import FavourLedger
from aog.systems.faith.foe_watch import FoeWatch
from aog.systems.faith.fresh_gear import FreshGear
from aog.systems.stats_system import StatsSystem


class Pledge:
    def __init__(
        self, content: ContentRegistry, stats: StatsSystem, ledger: FavourLedger
    ) -> None:
        self._content = content
        self._stats = stats
        self._ledger = ledger

    def leave(self, world: World, down: bool, events: list[BaseEvent]) -> None:
        faith = world.hero.faith
        assert faith is not None
        mark = f"{world.floor}:{'left' if down else 'back'}"
        if mark in faith.tally:
            return
        faith.tally[mark] = 1
        for deed in self._seen_going_down(world) if down else (c.WENT_BACK,):
            self._ledger.judge(world, deed, world.floor, events)

    def _seen_going_down(self, world: World) -> list[str]:
        hero, bag = world.hero, world.hero.inventory
        assert bag is not None
        known = world.identification.knows
        keys = [cell.partition("*")[0] for cell in bag.cells if cell]
        scrolls = [k for k in keys if k.startswith("scroll_")]
        residents = [m for m in world.entities[1:] if FoeWatch.counts(m)]
        noticed = sum(m.awareness.met for m in residents)
        answers = (
            (c.SLEEPER_SPARED, any(self.still_sleeps(m) for m in world.monsters())),
            (c.UNSEEN_FLOOR, residents and noticed * c.NOTICED_SHARE < len(residents)),
            (c.FULL_HEALTH, hero.health.hp >= self._stats.max_hp(hero)),
            (c.UNUSED_ENCHANT, any(k in c.ENCHANT_SCROLLS and known(k) for k in scrolls)),
            (c.UNREAD_SCROLL, any(not known(k) for k in scrolls)),
        )
        return [deed for deed, true in answers if true]

    @staticmethod
    def still_sleeps(monster: Entity) -> bool:
        """A sleeper the hero saw, who hasn't been disturbed."""
        assert monster.monster is not None
        asleep = monster.monster.pastime.kind == SLEEPING and not monster.awareness.aware
        return asleep and monster.awareness.seen_asleep

    def arrive(self, world: World) -> None:
        """On a new floor the shine wears off, and what was taken comes back."""
        hero, faith = world.hero, world.hero.faith
        if faith is None or hero.inventory is None:
            return
        FreshGear.new_floor(hero)
        faith.stuck_floor, faith.forgotten = 0, ""
        key = faith.taken[0]
        if not key:
            return
        faith.taken = ("", 0)
        cells = hero.inventory.cells
        name = world.content.item(key).name
        if None in cells:
            cells[cells.index(None)] = key
        else:
            world.floor_items.setdefault(hero.position.point, key)
        world.log(f"Your {name} is back. Gorrum didn't change a thing.", heard=True)

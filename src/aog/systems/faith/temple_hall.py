"""
Classes or Structs:
    TempleHall: What the gods say and do in the Polytheistic Temple.

Purpose:
    This module brings the hall of the gods to life.
    The hero's own god says what they think, and rivals quarrel over the hero's head.
    Whatever a god was still angry about happens outside, right after the hero has left.

Description:
    TempleHall is called by the portal command and by the FaithSystem after every action.
    A pair of rivals talks when the hero stands between their altars, once per visit.
    What was said is kept in the floor counters of the world, so a rewind takes it back.
"""

from __future__ import annotations

import math

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.world import World
from aog.systems.faith.constants import RELIC_FAVOUR, TEMPLE_FAVOUR
from aog.systems.faith.favour_ledger import FavourLedger

TALK = "talk:"
DETOUR = 2.5
QUARRELS: dict[tuple[str, str], tuple[str, str]] = {
    ("hroth", "hush"): (
        'Hroth: "I SAVED YOU A SEAT IN THE FRONT!"',
        "Sister Hush moves her chair to the back.",
    ),
    ("hush", "aldren"): (
        'Aldren: "Must you do it in the dark?"',
        "Sister Hush blows gently towards his candle.",
    ),
    ("aldren", "veshka"): (
        'Veshka: "Your candle is dripping on my ivy, dear."',
        'Aldren: "It is the only thing keeping me awake."',
    ),
    ("veshka", "ulla"): (
        'Veshka: "Sit down, you\'re bleeding."',
        'Ulla: "I know. Isn\'t it nice?"',
    ),
    ("gorrum", "ozmund"): (
        'Gorrum: "This drawing has no bottom half."',
        'Ozmund: "No. That\'s where I stopped."',
    ),
}


class TempleHall:
    def __init__(self, content: ContentRegistry, ledger: FavourLedger) -> None:
        self._content = content
        self._ledger = ledger

    def enter(self, world: World, events: list[BaseEvent]) -> None:
        """Called after a portal: a greeting inside, or the wrath that waited outside."""
        if not world.in_temple:
            self._pay(world, events)
            return
        for key in [key for key in world.floor_counters if key.startswith(TALK)]:
            del world.floor_counters[key]
        faith = world.hero.faith
        god = self._ledger.god_of(faith)
        if faith is None or god is None:
            world.log("Eight gods stop talking and look at you.")
            return
        mood = (faith.favour >= TEMPLE_FAVOUR) + (faith.favour >= RELIC_FAVOUR)
        world.log(god.says(god.hall[mood]), heard=True)

    def _pay(self, world: World, events: list[BaseEvent]) -> None:
        faith = world.hero.faith
        if faith is None:
            return
        owed, faith.owed = faith.owed, []
        for key in owed:
            world.log(f"{self._content.gods[key].name} has waited for you.", heard=True)
            self._ledger.displeasure.strike(world, key, events)

    def settle(self, world: World) -> None:
        """Let two rivals talk when the hero walks between them."""
        if not world.in_temple:
            return
        here = world.hero.position.point
        places = {god: spot for spot, god in world.altars.items()}
        for (one, other), lines in QUARRELS.items():
            mark = f"{TALK}{one}"
            if world.floor_counters.get(mark) or not {one, other} <= places.keys():
                continue
            if self._between(here, places[one], places[other]):
                world.floor_counters[mark] = 1
                for line in lines:
                    world.log(line, heard=True)
                return

    @staticmethod
    def _between(here: Point, one: Point, other: Point) -> bool:
        way = math.dist(here, one) + math.dist(here, other)
        return way <= math.dist(one, other) + DETOUR

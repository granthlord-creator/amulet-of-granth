"""
Classes or Structs:
    FavourLedger: Turns deeds into Favour and keeps to the limits of each floor.

Purpose:
    This module is the only place where Favour changes.
    It finds out what the hero's god thinks of a deed and how much that is worth.
    Limits for each floor keep Favour from being farmed.

Description:
    FavourLedger is given a deed key and looks it up among the tastes of the god.
    Every tier has a worth and a limit in the constants, shared by all gods.
    Changes are logged in the god's own words and announced with a FavourChangedEvent.
"""

from __future__ import annotations

from aog.components.faith_component import FaithComponent
from aog.content.content_registry import ContentRegistry
from aog.content.god_template import Deed, GodTemplate
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.favour_changed_event import FavourChangedEvent
from aog.systems.faith.constants import (
    DISLIKE,
    FAVOUR,
    HATE,
    LIKE,
    LOVE,
    MAX_FAVOUR,
    PASSIVE_FAVOUR,
    PER_FLOOR,
)


class FavourLedger:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def god_of(self, faith: FaithComponent | None) -> GodTemplate | None:
        return self._content.gods.get(faith.god) if faith is not None else None

    @staticmethod
    def opinion(god: GodTemplate, deed: str) -> tuple[str, Deed] | None:
        """The tier of a deed and the god's words for it, or None if the god doesn't care."""
        tastes = [(LIKE, like) for like in god.likes]
        tastes += [(LOVE, god.love), (DISLIKE, god.dislike), (HATE, god.hate)]
        return next((taste for taste in tastes if taste[1].deed == deed), None)

    def judge(self, world: World, deed: str, floor: int, events: list[BaseEvent]) -> None:
        """Let the hero's god react to a deed done on a floor."""
        faith = world.hero.faith
        god = self.god_of(faith)
        found = self.opinion(god, deed) if god is not None else None
        if faith is None or god is None or found is None:
            return
        tier, words = found
        mark = f"{floor}:{tier}"
        used, limit = faith.tally.get(mark, 0), PER_FLOOR[tier]
        if limit and used >= limit:
            return
        faith.tally[mark] = used + 1
        before = faith.favour
        faith.favour = max(0, min(MAX_FAVOUR, before + FAVOUR[tier]))
        world.log(god.says(words.line), heard=True)
        if faith.favour != before:
            events.append(FavourChangedEvent(god.key, faith.favour - before))
            self._tell_gifts(world, god, before, faith.favour)

    def _tell_gifts(self, world: World, god: GodTemplate, before: int, now: int) -> None:
        """Say which gifts came or went when Favour crossed their marks."""
        gifts = [(god.passive_name, PASSIVE_FAVOUR)]
        gifts += [(self._title(power.ability), power.favour) for power in god.powers]
        for name, mark in gifts:
            if before < mark <= now:
                world.log(f"{god.name} gives you {name}!", heard=True)
            elif now < mark <= before:
                world.log(f"{god.name} takes {name} away until you have {mark} Favour.", heard=True)

    @staticmethod
    def _title(ability: str) -> str:
        return ability.replace("_", " ").title()

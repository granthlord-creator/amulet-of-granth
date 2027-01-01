"""
Classes or Structs:
    FootnoteRules: Repeats the last power of the hero at half strength.

Purpose:
    This module finds out what a Footnote would do and then does it.
    The repeat costs nothing and doesn't touch the waiting time of the power.
    It never repeats a gift of a god, or Footnotes would have footnotes.

Description:
    FootnoteRules is given the registries of abilities and spells after both exist.
    The power goes to the same place when that still makes sense, and else to the nearest enemy.
    The hero deals half damage until FaithSystem settles the action.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.ability_used_event import AbilityUsedEvent
from aog.systems.abilities.ability_registry import AbilityRegistry
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.faith.power_memory import SPELL
from aog.systems.spells.spell_registry import SpellRegistry


class FootnoteRules:
    def __init__(
        self, content: ContentRegistry, abilities: AbilityRegistry, spells: SpellRegistry
    ) -> None:
        self._divine = {p.ability for god in content.gods.values() for p in god.powers}
        self._abilities = abilities
        self._spells = spells

    def title(self, player: Entity) -> str:
        """The name of the power that waits for its footnote, or an empty text."""
        last = player.faith.last_power if player.faith is not None else None
        if last is None:
            return ""
        kind, key = last[0], last[1]
        source = self._spells.get(key) if kind == SPELL else self._abilities.get(key)
        return source.display_name if source is not None else ""

    def refusal(self, world: World, player: Entity) -> str | None:
        last = player.faith.last_power if player.faith is not None else None
        if last is None:
            return "Nothing to repeat yet"
        kind, key, tile, source = last
        if kind == SPELL:
            return None if self._spell_tile(world, player, key, tile) else "Nobody to hit"
        ability = self._abilities.get(key)
        if ability is None or ability.unavailable(world, player) is not None:
            return f"{self.title(player)} can't be used now"
        if isinstance(ability, BaseTargetedAbility):
            found = self._ability_tile(world, player, ability, tile, source)
            return None if found is not None else "Nobody to hit"
        return None

    def repeat(self, world: World, player: Entity, events: list[BaseEvent]) -> None:
        assert player.faith is not None and player.faith.last_power is not None
        kind, key, tile, source = player.faith.last_power
        player.faint = True
        if kind == SPELL:
            aim, spell = self._spell_tile(world, player, key, tile), self._spells.get(key)
            assert aim is not None and spell is not None
            spell.cast(world, player, aim, events)
            return
        ability = self._abilities.get(key)
        assert ability is not None
        if isinstance(ability, BaseTargetedAbility):
            tile = self._ability_tile(world, player, ability, tile, source)
        events.append(AbilityUsedEvent(player.eid, key, tile))
        self._abilities.activate(world, player, ability, events, tile, source)

    def is_divine(self, key: str) -> bool:
        return key in self._divine

    def _ability_tile(
        self,
        world: World,
        player: Entity,
        ability: BaseTargetedAbility,
        tile: Point | None,
        source: Point | None,
    ) -> Point | None:
        """The old target if somebody still stands there, else the nearest one."""
        nearest = self._abilities.auto_tile(world, player, ability.key, source)
        tries = [t for t in (tile, nearest) if t is not None]
        peopled = [t for t in tries if world.blocker_at(*t) is not None]
        for spot in (*peopled, *tries):
            if self._abilities.look(world, player, ability, spot, source).valid:
                return spot
        return None

    def _spell_tile(
        self, world: World, player: Entity, key: str, tile: Point | None
    ) -> Point | None:
        spell = self._spells.get(key)
        if spell is None:
            return None
        nearest = spell.best_tile(world, player)
        tries = [t for t in (tile, nearest) if t is not None]
        peopled = [t for t in tries if world.blocker_at(*t) is not None]
        return next(
            (t for t in (*peopled, *tries) if spell.unavailable(world, player, t) is None), None
        )

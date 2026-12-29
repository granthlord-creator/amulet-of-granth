"""
Classes or Structs:
    TraitSources: Splits race, class, perk, gear and spell bonuses into labelled sources.

Purpose:
    This module answers who gives a bonus, so the race is never mixed up with the class.
    Race, class and perk modifiers are summed together by the rules, which hides their origin.
    The character sheet needs the same numbers one source at a time.

Description:
    TraitSources reads the modifiers of each trait through the injected ModifierSystem.
    Percent rules are split by applying one source after another and noting every step.
    It is pure logic that only reads the player, so any thread may call it on a snapshot.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

from aog.content.content_registry import ContentRegistry
from aog.content.item_template import ItemTemplate
from aog.core.item_key import ItemKey
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.buff_bonus import BuffBonus
from aog.systems.constants import BUFF_BONUSES, BUFFS
from aog.systems.item_naming_system import ItemNamingSystem
from aog.systems.stat_source import CLASS, GEAR, MAGIC, PERK, RACE, StatSource
from aog.systems.traits.modifier_system import ModifierSystem

Trait = tuple[str, str, Mapping[str, int], Mapping[str, int]]


class TraitSources:
    def __init__(
        self, content: ContentRegistry, modifiers: ModifierSystem, naming: ItemNamingSystem
    ) -> None:
        self._content = content
        self._modifiers = modifiers
        self._naming = naming

    def traits(self, player: Entity) -> list[Trait]:
        """Kind, label, attribute points and modifiers of the race, the class and each perk."""
        race, klass = self._modifiers.race(player), self._modifiers.player_class(player)
        rows: list[Trait] = [
            (RACE, f"{race.name} race", race.stats, race.mods),
            (CLASS, f"{klass.name} class", klass.stats, klass.mods),
        ]
        for perk in self._modifiers.perks(player):
            note = "mutation" if perk.mutation else "perk"
            rows.append((PERK, f"{perk.name} {note}", perk.stats, perk.mods))
        god = self._modifiers.blessing(player)
        if god is not None:
            rows.append((PERK, f"{god.passive_name} from {god.name}", {}, god.mods))
        return rows

    def has(self, player: Entity, key: str) -> bool:
        return self._modifiers.of(player).has(key)

    def attribute(self, player: Entity, key: str) -> list[StatSource]:
        return [
            StatSource(kind, label, stats.get(key, 0))
            for kind, label, stats, _ in self.traits(player)
        ]

    def mods(self, player: Entity, key: str, times: int = 1) -> list[StatSource]:
        """One source per trait for a modifier that is simply added, times a factor."""
        return [
            StatSource(kind, label, mods.get(key, 0) * times)
            for kind, label, _, mods in self.traits(player)
        ]

    def steps(self, player: Entity, key: str, result: Callable[[int], int]) -> list[StatSource]:
        """Split a rule on the summed modifier into what each trait changes in turn."""
        rows, total = [], 0
        for kind, label, _, mods in self.traits(player):
            before, total = result(total), total + mods.get(key, 0)
            rows.append(StatSource(kind, label, result(total) - before))
        return rows

    def gear(
        self, world: World, player: Entity, amount: Callable[[ItemTemplate, ItemKey], int]
    ) -> list[StatSource]:
        """One source per worn item; amount maps an item and its parsed key to a number."""
        return [
            StatSource(
                GEAR,
                self._naming.name(world, key),
                amount(self._content.item(key), ItemKey.parse(key)),
            )
            for key in player.equipment.slots.values()
        ]

    @staticmethod
    def buff(player: Entity, key: str, amount: int) -> list[StatSource]:
        turns = player.status.buffs.get(key)
        if turns is None:
            return []
        return [StatSource(MAGIC, f"{BUFFS[key].display_name} ({turns} turns)", amount)]

    @classmethod
    def buffs(cls, player: Entity, amount: Callable[[BuffBonus], int]) -> list[StatSource]:
        """Sources from every active spell effect that carries plain bonuses."""
        rows: list[StatSource] = []
        for key in sorted(player.status.buffs):
            if key in BUFF_BONUSES:
                rows += cls.buff(player, key, amount(BUFF_BONUSES[key]))
        return rows

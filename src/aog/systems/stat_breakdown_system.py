"""
Classes or Structs:
    StatBreakdownSystem: Explains where every number of the character sheet comes from.

Purpose:
    This module splits totals into race, class, levels, perks, gear and magic.
    Players could not tell which of these gave a bonus while only the sum was shown.
    It explains the results of the StatsSystem without changing any rule.

Description:
    StatBreakdownSystem is a Facade over TraitSources and CombatStatSources.
    The total always comes from the StatsSystem, and a limit is listed as its own source.
    It is pure logic that only reads the world, and the tests check that the parts add up.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.constants import RESIST_NAMES, STATS
from aog.content.content_registry import ContentRegistry
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.combat_stat_sources import MARTIAL_LABEL, CombatStatSources
from aog.systems.constants import HASTE_SPEED, MARTIAL_SPEED, SLOTH_SPEED
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.systems.item_naming_system import ItemNamingSystem
from aog.systems.ranged.ranged_system import RangedSystem
from aog.systems.resistance_sources import ResistanceSources
from aog.systems.stat_source import BASE, CLASS, LEVEL, MAGIC, StatBreakdown, StatSource
from aog.systems.stats_system import StatsSystem
from aog.systems.trait_sources import TraitSources


class StatBreakdownSystem(BaseSystem):
    def __init__(
        self,
        content: ContentRegistry,
        stats: StatsSystem,
        naming: ItemNamingSystem,
        ranged: RangedSystem,
    ) -> None:
        super().__init__(content)
        self._stats = stats
        self._ranged = ranged
        self._traits = TraitSources(content, stats.modifiers, naming)
        self._combat = CombatStatSources(content, self._traits, ranged)
        self._resists = ResistanceSources(self._traits)

    def breakdown(self, world: World, key: str) -> StatBreakdown:
        """The sources of an attribute, one of COMBAT_STATS, or the resistance to an element."""
        derived = self._stats.derive(world.player)
        if key in STATS:
            sources = self._attribute(world, world.player, key, derived.martial)
            return self._balanced(derived.attribute(key), sources)
        if key in RESIST_NAMES:
            return self._balanced(derived.resists[key], self._resists.of(world, key))
        return self._balanced(self._total(world.player, key), self._combat.of(world, key, derived))

    def _total(self, player: Entity, key: str) -> int:
        if key == "max_mana":
            return self._stats.max_mana(player)
        if key == "shot":
            power = self._ranged.shot_power(player, self._ranged.loadout(player))
            return SetupTraits.shown(power, self._stats.modifiers.of(player))
        derived = self._stats.derive(player)
        if key == "damage":
            return SetupTraits.shown(derived.phys_min, derived.mods)
        return getattr(derived, key)

    @staticmethod
    def _balanced(total: int, sources: list[StatSource]) -> StatBreakdown:
        kept = [source for source in sources if source.amount]
        gap = total - sum(source.amount for source in kept)
        if gap:
            kept.append(StatSource(BASE, "Cannot go lower" if gap > 0 else "Limit reached", gap))
        return StatBreakdown(total, tuple(kept))

    def _attribute(
        self, world: World, player: Entity, key: str, martial: bool
    ) -> list[StatSource]:
        progress, traits = player.progression, self._traits
        innate = traits.attribute(player, key)
        levels = progress.level_ups.get(key, 0)
        lasting = progress.stats.get(key, 0) - levels - sum(source.amount for source in innate)
        sure_footed = key == "spd" and self._stats.modifiers.of(player).has(mk.HEAVY_NO_SLOW)

        def worn(item, _) -> int:
            value = item.stats.get(key, 0)
            return 0 if sure_footed and item.heavy and value < 0 else value

        sources = [
            *innate,
            StatSource(LEVEL, "Level-ups", levels),
            *traits.gear(world, player, worn),
            *traits.buffs(player, lambda bonus: bonus.stats.get(key, 0)),
            StatSource(MAGIC, "Lasting magic", lasting),
        ]
        if key == "spd":
            sources.append(StatSource(CLASS, MARTIAL_LABEL, MARTIAL_SPEED if martial else 0))
            sources += traits.buff(player, "haste", HASTE_SPEED)
            sources += traits.buff(player, "sloth", -SLOTH_SPEED)
        return sources

"""
Classes or Structs:
    LevelUpSystem: Spends level-up points on attributes and previews what a point would do.

Purpose:
    This module lets the player decide how their hero grows.
    A preview shows real numbers before the choice, because a chosen point stays for good.
    Speed is left out, as extra turns every level would beat every other choice.

Description:
    LevelUpSystem changes the player's ProgressionComponent and lowers the world's stat points.
    The preview copies the player with StateCopier and compares derived stats before and after.
    It is called by ChooseStatCommand on the main thread and holds no state of its own.
"""

from __future__ import annotations

from aog.content.constants import LEVEL_UP_STATS, STAT_NAMES
from aog.content.content_registry import ContentRegistry
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.ecs.state_copier import StateCopier
from aog.ecs.world import World
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.systems.ranged.ranged_system import RangedSystem
from aog.systems.stats_system import StatsSystem

Change = tuple[str, str, str]


class LevelUpSystem(BaseSystem):
    def __init__(self, content: ContentRegistry, stats: StatsSystem, ranged: RangedSystem) -> None:
        super().__init__(content)
        self._stats = stats
        self._ranged = ranged

    def choose(self, world: World, key: str) -> bool:
        """Spend one point; False when there is none or the attribute cannot be raised."""
        if world.stat_points <= 0 or key not in LEVEL_UP_STATS:
            return False
        player = world.player
        before = self._stats.max_hp(player)
        self._raise(player, key)
        world.stat_points -= 1
        player.health.hp += max(0, self._stats.max_hp(player) - before)
        world.log(f"+1 {STAT_NAMES[key]}.")
        return True

    def preview(self, player: Entity, key: str) -> list[Change]:
        """Label, value now and value after for every number the point would change."""
        twin = StateCopier.copy(player)
        self._raise(twin, key)
        pairs = zip(self._numbers(player), self._numbers(twin))
        return [(label, old, new) for (label, old), (_, new) in pairs if old != new]

    @staticmethod
    def _raise(player: Entity, key: str) -> None:
        progression = player.progression
        assert progression is not None
        for table in (progression.stats, progression.level_ups):
            table[key] = table.get(key, 0) + 1

    def _numbers(self, player: Entity) -> list[tuple[str, str]]:
        derived = self._stats.derive(player)
        shot = self._ranged.shot_power(player, self._ranged.loadout(player))
        shown, mods = SetupTraits.shown, derived.mods
        return [
            ("Health", str(derived.max_hp)),
            ("Mana", str(self._stats.max_mana(player))),
            ("Damage", f"{shown(derived.phys_min, mods)}-{shown(derived.phys_max, mods)}"),
            ("Shot damage", str(shown(shot, mods))),
            ("Spell power", f"{self._stats.ability_pct(player)}%"),
            ("Crit", f"{derived.crit}%"),
            ("Dodge", f"{derived.dodge}%"),
            ("Stealth", str(derived.stealth)),
        ]

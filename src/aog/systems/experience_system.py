"""
Classes or Structs:
    ExperienceSystem: Awards experience and handles level-ups.

Purpose:
    This module turns kills into character growth.
    Each level adds maximum health and one attribute from the class's growth cycle.
    The level cap and the steep late curve come from the progression data.

Description:
    ExperienceSystem adds experience and loops while the next threshold in the xp table is reached.
    Each level picks the next stat from the class's level_stats tuple and raises current health too.
    Every level also lets the injected PerkSystem offer perks or grow a mutation.
"""

from __future__ import annotations

from aog.content.constants import STAT_NAMES
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.base_system import BaseSystem
from aog.ecs.world import World
from aog.events.level_gained_event import LevelGainedEvent
from aog.systems.constants import HP_PER_VIT
from aog.systems.traits.perk_system import PerkSystem


class ExperienceSystem(BaseSystem):
    def __init__(self, content: ContentRegistry, perks: PerkSystem | None = None) -> None:
        super().__init__(content)
        self._perks = perks

    def gain(self, world: World, amount: int, events: list[BaseEvent]) -> None:
        player = world.player
        progression = player.progression
        assert progression is not None
        rules = self._content.progression
        progression.xp += amount
        while (
            progression.level < rules.max_level
            and progression.xp >= rules.xp_table[progression.level + 1]
        ):
            progression.level += 1
            cycle = self._content.classes[progression.class_key].level_stats or ("vit",)
            stat = cycle[(progression.level - 2) % len(cycle)]
            progression.stats[stat] = progression.stats.get(stat, 0) + 1
            gain = rules.hp_per_level + (HP_PER_VIT if stat == "vit" else 0)
            player.health.hp += gain
            events.append(LevelGainedEvent(player.eid, progression.level, stat))
            world.log(
                f"You reach level {progression.level}! +1 {STAT_NAMES[stat]}, +{gain} Max HP."
            )
            if self._perks is not None:
                self._perks.on_level(world, progression.level)

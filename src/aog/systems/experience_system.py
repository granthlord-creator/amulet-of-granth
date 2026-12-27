"""
Classes or Structs:
    ExperienceSystem: Awards experience and handles level-ups.

Purpose:
    This module turns kills into character growth.
    Each level adds maximum health and one attribute point for the player to spend.
    The level cap and the steep late curve come from the progression data.

Description:
    ExperienceSystem adds experience and loops while the next threshold in the xp table is reached.
    Each level adds a stat point to the world, which LevelUpSystem spends on the player's choice.
    Every level also lets the injected PerkSystem offer perks or grow a mutation.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.base_system import BaseSystem
from aog.ecs.world import World
from aog.events.level_gained_event import LevelGainedEvent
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
            world.stat_points += 1
            player.health.hp += rules.hp_per_level
            events.append(LevelGainedEvent(player.eid, progression.level))
            world.log(f"You reach level {progression.level}! +{rules.hp_per_level} Max HP.")
            if self._perks is not None:
                self._perks.on_level(world, progression.level)

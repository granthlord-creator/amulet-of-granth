"""
Classes or Structs:
    LayOnHandsAbility: Heals the Paladin once on every floor.

Purpose:
    This module gives the Paladin one sure rescue on each floor.
    It heals twice as much on Holy Ground, so it rewards making a stand first.
    Walking up and down the stairs never brings it back, only a new floor does.

Description:
    LayOnHandsAbility has no recharge and counts its use in the World's floor counters.
    FloorSystem clears those counters when the hero enters a floor for the first time.
    Whatever weakens healing in general weakens this too.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import HANDS_HOLY_PCT, HANDS_PCT, HOLY_COLOR, LAY_ON_HANDS
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.guard_rules import GuardRules


class LayOnHandsAbility(BaseAbility):
    key = LAY_ON_HANDS
    display_name = "Lay on Hands"
    summary = "Heal yourself, once per floor."
    once_per_floor = True
    description = (
        "Lay on Hands: heal 20% of your maximum health, or 40% on Holy Ground. "
        "Once per floor, and only a new floor brings it back"
    )
    glyph = "LH"
    icon_color = HOLY_COLOR

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def unavailable(self, world: World, player: Entity) -> str | None:
        if world.floor_counters.get(LAY_ON_HANDS):
            return "Already used on this floor"
        if player.health.hp >= self._stats.max_hp(player):
            return "You are not hurt"
        return None

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        world.floor_counters[LAY_ON_HANDS] = 1
        share = HANDS_HOLY_PCT if GuardRules.on_holy_ground(world, player) else HANDS_PCT
        power = max(0, 100 + self._stats.modifiers.of(player).get(mk.HEALING_PCT))
        amount = max(1, self._stats.max_hp(player) * share * power // 10000)
        healed = self._combat.heal(player, amount, events)
        world.log(f"Your hands glow, and your wounds close. You heal {healed}.")
        return self._stats.move_time(player)

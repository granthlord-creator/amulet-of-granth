"""
Classes or Structs:
    BloodHarvestAbility: Ends every curse in one burst of blood.

Purpose:
    This module is the payoff of a Blood Warlock's debt.
    Every cursed enemy takes damage that grows with the health the hero has paid.
    Enemies that die from it pay that health back, so risk turns into relief.

Description:
    BloodHarvestAbility hits each cursed enemy once, and shared pain is switched off for it.
    The debt is read before the first hit, because the first death already lowers it.
    Survivors lose their curse, which makes room for new ones.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.blood_debt import BloodDebt
from aog.systems.crafts.constants import BLOOD_CURSE, HARVEST_POWER
from aog.systems.crafts.curse_rules import CurseRules
from aog.systems.stats_system import StatsSystem


class BloodHarvestAbility(BaseAbility):
    key = "blood_harvest"
    display_name = "Blood Harvest"
    summary = "End all curses in one burst of blood."
    cooldown = 12
    description = (
        "Blood Harvest: end all curses; each cursed enemy takes a heavy hit "
        "plus all the health you owe"
    )
    glyph = "HA"
    icon_color = (235, 60, 60)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def _power(self, player: Entity) -> int:
        return self._stats.ability_damage(player, HARVEST_POWER) + BloodDebt.owed(player)

    def note(self, player: Entity) -> str:
        return f"Hits for {self._power(player)} right now."

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if CurseRules.cursed(world) else "Nobody is cursed"

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        power = self._power(player)
        world.log("You call the cursed blood home!")
        for monster in CurseRules.cursed(world):
            if monster.alive:
                self._combat.spell_hit(world, player, monster, power, events, shared=False)
            monster.status.dots.pop(BLOOD_CURSE, None)
        return self._stats.move_time(player)

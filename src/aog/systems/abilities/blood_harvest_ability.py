"""
Classes or Structs:
    BloodHarvestAbility: Ends every curse in one burst of blood.

Purpose:
    This module is the payoff of a Blood Warlock's debt.
    Every cursed enemy takes damage that grows with their number and the health the hero paid.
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
from aog.systems.crafts.constants import BLOOD_CURSE, HARVEST_DEBT_CAP_PCT, HARVEST_POWERS
from aog.systems.crafts.curse_heirs import TURNS
from aog.systems.crafts.curse_rules import CurseRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.stats_system import StatsSystem


class BloodHarvestAbility(BaseAbility):
    key = "blood_harvest"
    magic = True
    display_name = "Blood Harvest"
    summary = "End all curses in one burst of blood."
    cooldown = 8
    description = "Ends all curses. Each cursed enemy takes a hit plus the health you owe."
    glyph = "HA"
    icon_color = (235, 60, 60)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        one, two, three = (
            forecast.magic(world, player, self._power(player, count)) for count in (1, 2, 3)
        )
        return (Fact("Damage", f"{one}, {two} or {three} with 1, 2 or 3 cursed", HARM),)

    def _power(self, player: Entity, cursed: int) -> int:
        """Damage to each cursed enemy, which grows with how many there are."""
        base = HARVEST_POWERS[min(cursed, len(HARVEST_POWERS)) - 1]
        return self._stats.ability_damage(player, base) + self._debt(player)

    def _debt(self, player: Entity) -> int:
        """The part of the debt that counts, at most half of the hero's maximum health."""
        most = self._stats.max_hp(player) * HARVEST_DEBT_CAP_PCT // 100
        return min(BloodDebt.owed(player), most)

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if CurseRules.cursed(world) else "Nobody is cursed"

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        cursed = CurseRules.cursed(world)
        power = self._power(player, len(cursed))
        world.log("You call the cursed blood home!")
        for monster in cursed:
            monster.status.dots[BLOOD_CURSE][TURNS] = 0  # An ended curse has no heir.
        for monster in cursed:
            if monster.alive:
                self._combat.spell_hit(world, player, monster, power, events, shared=False)
            monster.status.dots.pop(BLOOD_CURSE, None)
        return self._stats.move_time(player)

    def reap(self, world: World, player: Entity, events: list[BaseEvent]) -> None:
        """Let every cursed enemy pay as in a harvest, but leave the curses on them."""
        cursed = CurseRules.cursed(world)
        power = self._power(player, len(cursed))
        for monster in cursed:
            if monster.alive:
                self._combat.spell_hit(world, player, monster, power, events, shared=False)

"""
Classes or Structs:
    BloodBoltAbility: Blood Warlock spell that hurls a bolt of blood at the nearest enemy.

Purpose:
    This module is the warlock's main ranged attack.
    It costs health instead of a long cooldown, so it can be cast again and again.
    Damage grows with Intelligence, and lifesteal from melee helps pay the price.

Description:
    BloodBoltAbility implements the BaseAbility Strategy with an hp_cost_pct blood price.
    The UseAbilityCommand takes the blood before the bolt is cast.
    The bolt deals spell damage through CombatSystem to the nearest visible enemy.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.stats_system import StatsSystem

BOLT_RANGE = 7
BOLT_BASE = 5


class BloodBoltAbility(BaseAbility):
    key = "blood_bolt"
    display_name = "Blood Bolt"
    cooldown = 1
    hp_cost_pct = 8
    description = "Blood Bolt: costs 8% health, blasts the nearest enemy"
    glyph = "BB"
    icon_color = (220, 30, 50)

    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def unavailable(self, world: World, player: Entity) -> str | None:
        if AbilityTargeting.nearest_visible(world, player, BOLT_RANGE):
            return None
        return "No enemy in sight"

    def activate(self, world: World, player: Entity, events: list[BaseEvent]) -> int:
        target = AbilityTargeting.nearest_visible(world, player, BOLT_RANGE)
        assert target is not None
        damage = BOLT_BASE + self._stats.derive(player).intelligence
        dealt = self._combat.spell_hit(world, player, target, damage, events)
        world.log(f"Your blood bolt strikes the {target.name} for {dealt}.")
        return self._stats.attack_time(player)

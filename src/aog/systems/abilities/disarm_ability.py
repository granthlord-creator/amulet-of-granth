"""
Classes or Structs:
    DisarmAbility: Knocks the weapon out of an enemy's grip for a few turns.

Purpose:
    This module lets the Warrior take the danger out of one strong enemy.
    A disarmed enemy deals half damage in melee and can't shoot.
    Bosses find their weapon again much sooner than others.

Description:
    DisarmAbility gives an adjacent enemy the disarmed buff and deals no damage.
    CombatSystem halves the blows of a disarmed enemy.
    MonsterCaster keeps it from using arrows and chains.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.constants import MONSTER_BUFFS
from aog.systems.crafts.constants import DISARM_BOSS_TURNS, DISARMED
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview


class DisarmAbility(BaseTargetedAbility):
    key = "disarm"
    display_name = "Disarm"
    summary = "An enemy deals half damage and can't shoot."
    cooldown = 12
    description = "The enemy deals half damage and can't shoot."
    glyph = "DI"
    icon_color = (160, 190, 210)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(MONSTER_BUFFS[DISARMED].turns, DISARM_BOSS_TURNS),)

    def unavailable(self, world: World, player: Entity) -> str | None:
        return None if AbilityTargeting.adjacent(world, player) else "No enemy in reach"

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        if AbilityTargeting.adjacent_at(world, player, tile) is None:
            return TargetPreview(reason="Choose an enemy next to you")
        return TargetPreview(area=(tile,), valid=True, color=self.icon_color)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        target = AbilityTargeting.adjacent_at(world, player, tile)
        assert target is not None
        boss = BossRules.is_boss(target)
        turns = DISARM_BOSS_TURNS if boss else MONSTER_BUFFS[DISARMED].turns
        target.status.buffs[DISARMED] = turns
        target.awareness.notice(player.position.point)
        events.append(StatusAppliedEvent(target.eid, DISARMED, turns))
        world.log(f"You disarm the {target.name}!")
        return self._stats.attack_time(player)

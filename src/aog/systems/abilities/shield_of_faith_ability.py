"""
Classes or Structs:
    ShieldOfFaithAbility: Closes the Holy Ground to arrows and spells.

Purpose:
    This module protects a Paladin who makes a stand against archers and casters.
    It needs a Holy Ground, because it is the ground that is shielded and not the hero.
    Stepping off the ground means stepping out of the protection.

Description:
    ShieldOfFaithAbility starts a buff on the hero that lasts a few turns.
    ShieldOfFaith does the work whenever a shot or a spell reaches the edge of the ground.
    It costs the time of a normal step.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.constants import BUFFS
from aog.systems.crafts.constants import FAITH, HOLY_COLOR
from aog.systems.crafts.holy_ground_rules import HolyGroundRules
from aog.systems.crafts.pilgrim_ground import PilgrimGround
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.stats_system import StatsSystem


class ShieldOfFaithAbility(BaseAbility):
    key = FAITH
    display_name = "Shield of Faith"
    summary = "No arrows or spells into Holy Ground."
    cooldown = 20
    description = "Arrows and spells can't enter your Holy Ground."
    glyph = "SF"
    icon_color = HOLY_COLOR

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (FactText.duration(BUFFS[FAITH].turns),)

    def unavailable(self, world: World, player: Entity) -> str | None:
        ground = HolyGroundRules.of(world, player) or PilgrimGround.of(world)
        return None if ground else "You have no Holy Ground"

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        turns = BUFFS[FAITH].turns
        player.status.buffs[FAITH] = turns
        events.append(StatusAppliedEvent(player.eid, FAITH, turns))
        world.log("A wall of light rises around your Holy Ground.")
        return self._stats.move_time(player)

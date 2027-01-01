"""
Classes or Structs:
    ForgetAbility: Hush's second gift, which takes the hero out of one mind.

Purpose:
    This module makes one enemy forget that the hero exists.
    It is a way out of a fight that went wrong, or a second chance for a backstab.
    Nobody is hurt by it, which suits Sister Hush.

Description:
    ForgetAbility clears the awareness of the target and keeps it from noticing anything for a
    while.
    Bosses never forget, but they lose a turn while they try to remember.
    A thief forgets the hero too, and keeps what it took.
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
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.faith import constants as c
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview


class ForgetAbility(BaseTargetedAbility):
    key = c.FORGET
    display_name = "Forget"
    summary = "One enemy forgets you."
    cooldown = 25
    description = "An enemy forgets that you exist. A boss only loses a turn."
    glyph = "FO"
    icon_color = (150, 170, 230)
    max_range = c.FORGET_RANGE

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Notices nothing for", FactText.turns(c.FORGETFUL_TURNS)),)

    def preview(self, world: World, player: Entity, tile: Point) -> TargetPreview:
        near = AbilityTargeting.visible_within(world, player, self.max_range)
        target = next((m for m in near if m.position.point == tile), None)
        if target is None:
            return TargetPreview(reason="Choose an enemy you can see")
        if not target.awareness.aware:
            return TargetPreview(reason="It doesn't know you")
        return TargetPreview(area=(tile,), valid=True, color=self.icon_color)

    def auto_tile(self, world: World, player: Entity) -> Point | None:
        near = AbilityTargeting.visible_within(world, player, self.max_range)
        aware = [m for m in near if m.awareness.aware]
        if not aware:
            return None
        here = player.position
        nearest = min(aware, key=lambda m: (m.position.distance_to(here), m.eid))
        return nearest.position.point

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        assert tile is not None
        target = world.blocker_at(*tile)
        assert target is not None and target.monster is not None
        target.monster.brain.interrupt()
        events.append(StatusAppliedEvent(target.eid, c.FORGET, c.FORGETFUL_TURNS))
        if BossRules.is_boss(target):
            target.energy.energy -= self._stats.move_time(target)
            world.log(f"The {target.name} loses the thread for a moment.")
            return self._stats.move_time(player)
        target.awareness.forget()
        target.monster.brain.settle()
        target.status.buffs[c.FORGETFUL] = c.FORGETFUL_TURNS
        world.log(f"Sister Hush closes a door in the mind of the {target.name}.")
        return self._stats.move_time(player)

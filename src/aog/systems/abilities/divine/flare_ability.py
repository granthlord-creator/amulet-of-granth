"""
Classes or Structs:
    FlareAbility: Aldren's first gift, a light that blinds everyone near.

Purpose:
    This module buys the hero two turns when too many are close.
    It also shows whoever hides in the dark.
    Blinded enemies can't aim, cast or follow.

Description:
    FlareAbility uses the same blindness as the Ranger's Falcon.
    Sleepers in closed coffins are shown by taking away their hiding place.
    Bosses blink once and go on.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.faith.undead import Undead
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.facts.fact_text import FactText
from aog.systems.faith import constants as c
from aog.systems.ranged.constants import BLINDED
from aog.systems.stats_system import StatsSystem


class FlareAbility(BaseAbility):
    key = c.FLARE
    display_name = "Flare"
    summary = "Blind everyone around you."
    cooldown = 25
    description = "A flash blinds everyone around you and shows whatever hides."
    glyph = "FL"
    icon_color = (255, 236, 170)

    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (
            Fact("Reach", FactText.tiles(c.FLARE_RADIUS)),
            FactText.duration(c.FLARE_TURNS, c.FLARE_BOSS_TURNS),
        )

    def reach_text(self, player: Entity) -> str:
        return FactText.tiles(c.FLARE_RADIUS)

    def _keep_awake(
        self, world: World, player: Entity, monster: Entity, events: list[BaseEvent]
    ) -> None:
        """A Sleepless Ring burns the undead and holds everybody else."""
        if Undead.is_one(world, monster):
            power = max(1, c.SLEEPLESS_BURN * self._stats.ability_pct(player) // 100)
            AfflictionSystem.apply_dot(monster, "burn", power, c.SLEEPLESS_BURN_TURNS, events)
        elif not BossRules.is_boss(monster):
            monster.status.buffs["rooted"] = max(
                c.SLEEPLESS_HOLD, monster.status.buffs.get("rooted", 0)
            )
            events.append(StatusAppliedEvent(monster.eid, "rooted", c.SLEEPLESS_HOLD))

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        for monster in world.monsters():
            near = monster.position.distance_to(player.position) <= c.FLARE_RADIUS
            if near and world.lurking(monster) and monster.monster is not None:
                monster.monster.pastime.settle()
        sleepless = self._stats.modifiers.of(player).has(mk.SLEEPLESS_RING)
        caught = AbilityTargeting.visible_within(world, player, c.FLARE_RADIUS)
        for monster in caught:
            assert monster.monster is not None
            turns = c.FLARE_BOSS_TURNS if BossRules.is_boss(monster) else c.FLARE_TURNS
            monster.status.buffs[BLINDED] = max(turns, monster.status.buffs.get(BLINDED, 0))
            monster.awareness.blind_goal = monster.awareness.last_seen
            monster.monster.brain.interrupt()
            if sleepless:
                self._keep_awake(world, player, monster, events)
            events.append(StatusAppliedEvent(monster.eid, c.FLARE, turns))
        world.log("For a moment there is no dark at all.")
        return self._stats.move_time(player)

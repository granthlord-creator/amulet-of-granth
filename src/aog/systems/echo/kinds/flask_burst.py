"""
Classes or Structs:
    FlaskBurst: The blast of a living flask and the trail that drips out of it.

Purpose:
    This module turns a list of ingredients into damage and conditions.
    Every flask hits like one full bomb, and each ingredient adds its own effect.
    It uses the rules of real bombs, so better bombs also make better flasks.

Description:
    The blast belongs to the hero, which gives it full strength and all bomb upgrades.
    A potion that was poured into the bomb that broke the flask works on the group as well.
    The trail uses the pools of the Alchemist's other flasks, and stone becomes sharp splinters.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.echo_state import EchoState
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.echo_burst_event import EchoBurstEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.crafts.constants import (
    BOMB_POWER,
    BURNING_TAR,
    CALTROPS,
    CALTROPS_COLOR,
    CALTROPS_TURNS,
    TAR_FIRE_COLOR,
    TAR_FIRE_POWER,
    TAR_FIRE_TURNS,
)
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.echo.constants import (
    ACID_MIX,
    FIRE_MIX,
    FIRE_PCT,
    FLASK_COLORS,
    FLASK_RADIUS,
    GRAND_FACTOR,
    MIX_TURNS,
    SPLINTER_POWER,
    STONE_MIX,
    TAR_MIX,
)
from aog.systems.echo.kinds.echo_toolkit import EchoToolkit
from aog.world.blast_area import BlastArea

GRAND_KINDS = 3


class FlaskBurst:
    def __init__(self, kit: EchoToolkit) -> None:
        self._kit = kit

    def power(self, hero: Entity, echo: EchoState, grand: bool) -> int:
        """One full bomb, and half of one more for each dose of fire."""
        brews = self._kit.brews
        bomb = self._kit.stats.ability_damage(hero, BOMB_POWER + brews.bonus(hero))
        whole = brews.strengthen(echo.brew, bomb)
        whole = whole * (100 + FIRE_PCT * echo.recipe.count(FIRE_MIX)) // 100
        return whole * GRAND_FACTOR if grand and len(set(echo.recipe)) >= GRAND_KINDS else whole

    def go_off(
        self, world: World, echo: EchoState, events: list[BaseEvent], grand: bool
    ) -> None:
        hero, center = world.hero, echo.body.position.point
        power = self.power(hero, echo, grand)
        area = BlastArea.square(world.game_map, center, FLASK_RADIUS)
        color = FLASK_COLORS[echo.recipe[-1]]
        events.append(EchoBurstEvent(*center, FLASK_RADIUS, color, echo.kind))
        caught = [m for m in world.monsters() if m.position.point in area]
        poison = self._kit.brews.poison_power(hero)
        for foe in sorted(caught, key=lambda m: m.eid):
            if not foe.alive:
                continue
            self._kit.combat.spell_hit(world, hero, foe, power, events)
            self._mix(foe, echo.recipe, events)
            self._kit.brews.splash(foe, echo.brew, poison, events)
        self._kit.flasks.ignite(world, hero, area, events)

    def _mix(self, foe: Entity, recipe: list[str], events: list[BaseEvent]) -> None:
        """Let every ingredient that isn't fire work on one enemy."""
        if not foe.alive:
            return
        acid, tar, stone = (recipe.count(kind) for kind in (ACID_MIX, TAR_MIX, STONE_MIX))
        if acid:
            turns = ChampionRules.control(foe, acid * MIX_TURNS)
            foe.status.buffs["melted"] = max(turns, foe.status.buffs.get("melted", 0))
            events.append(StatusAppliedEvent(foe.eid, "melted", turns))
        if tar:
            self._kit.afflictions.apply_condition(foe, "slowed", tar * MIX_TURNS, events)
        if stone:
            held = 1 if BossRules.is_boss(foe) else stone
            StunRules.stun(self._kit.stats, foe, held, events, "petrified")

    def drip(self, world: World, kind: str, tile: Point, events: list[BaseEvent]) -> None:
        """Leave a little of the first ingredient on a tile the flask has left."""
        hero, flasks = world.hero, self._kit.flasks
        if kind == ACID_MIX:
            flasks.spill_acid(world, hero, tile, (tile,), events)
        elif kind == TAR_MIX:
            flasks.spill_tar(world, hero, tile, (tile,), events)
        elif kind == FIRE_MIX:
            self._lay(world, BURNING_TAR, tile, TAR_FIRE_TURNS, TAR_FIRE_POWER, events)
        else:
            self._lay(world, CALTROPS, tile, CALTROPS_TURNS, SPLINTER_POWER, events)

    def _lay(
        self,
        world: World,
        key: str,
        tile: Point,
        turns: int,
        power: int,
        events: list[BaseEvent],
    ) -> None:
        self._kit.zones.create(
            world,
            world.hero,
            key,
            (tile,),
            turns,
            events,
            power=self._kit.flasks.power(world.hero, power),
            color=TAR_FIRE_COLOR if key == BURNING_TAR else CALTROPS_COLOR,
            data={"x": tile[0], "y": tile[1]},
        )

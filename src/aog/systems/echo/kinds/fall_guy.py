"""
Classes or Structs:
    FallGuy: The Rogue's Echo, which runs where it is sent and takes everybody along.

Purpose:
    This module gives the Rogue a way out of a fight that is also a way back into it.
    Every enemy that saw the Rogue chases the Echo, which fights whatever reaches it.
    The Rogue is hidden in the meantime, so the first stab is a backstab.

Description:
    FallGuy is a class Echo Strategy that never repeats the erased turns.
    LuredFoes steers the enemies, and the buffs hidden and ambush do the rest for the Rogue.
    An Echo without orders runs to the farthest open tile in sight, so a peek works too.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.constants import TICK
from aog.core.types import Point
from aog.ecs.echo_scope import EchoScope
from aog.ecs.echo_state import EchoState
from aog.ecs.world import World
from aog.events.echo_deed_event import EchoDeedEvent
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.kunai_ability import KunaiAbility
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.crafts.blade_venom import BladeVenom
from aog.systems.echo.constants import (
    FALL_GUY_PACE,
    FALL_GUY_REACH,
    FALL_GUY_TURNS,
    HIDDEN_TURNS,
    LAUGH_TURNS,
    LOUD_REACH,
)
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho
from aog.systems.echo.lured_foes import FALL_GUY, HIDDEN, LuredFoes
from aog.systems.targeting.target_preview import TargetPreview

AMBUSH = "ambush"


class FallGuy(BaseClassEcho):
    key = FALL_GUY

    def promise(self, world: World, turns: int) -> str:
        return "Click where your Echo should run"

    def greeting(self, world: World, echo: EchoState) -> str:
        return "Your Echo runs, and you melt into the shadows."

    def question(self, world: World) -> str:
        return "Send your Echo"

    def look(self, world: World, tile: Point) -> TargetPreview:
        if not world.game_map.in_bounds(*tile) or not world.is_visible(*tile):
            return TargetPreview(reason="You can't see there")
        if not world.game_map.walkable[tile]:
            return TargetPreview(reason="There is a wall")
        x, y = world.hero.position.point
        if max(abs(tile[0] - x), abs(tile[1] - y)) > FALL_GUY_REACH:
            return TargetPreview(reason="Too far away")
        return TargetPreview(area=(tile,), valid=True)

    def best_tile(self, world: World) -> Point | None:
        """The open tile in sight that is farthest from the hero."""
        x, y = world.hero.position.point
        reach = range(-FALL_GUY_REACH, FALL_GUY_REACH + 1)
        seen = [(x + dx, y + dy) for dx in reach for dy in reach]
        open_tiles = [
            t for t in seen if self.look(world, t).valid and world.blocker_at(*t) is None
        ]
        return max(
            open_tiles, key=lambda t: ((t[0] - x) ** 2 + (t[1] - y) ** 2, t), default=None
        )

    def release(self, world: World, echo: EchoState) -> None:
        echo.left = FALL_GUY_TURNS
        echo.aim = echo.aim or self.best_tile(world)
        echo.foes = [m.eid for m in world.monsters() if m.awareness.aware]
        self._hide(world, HIDDEN_TURNS)

    @staticmethod
    def _hide(world: World, turns: int) -> None:
        buffs = world.hero.status.buffs
        for key in (HIDDEN, AMBUSH):
            buffs[key] = max(turns, buffs.get(key, 0))

    def begin(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        events.append(EchoDeedEvent(self.key, world.hero.position.point))
        if not self.mods(world).has(mk.LOUD_MOUTH):
            return
        here = echo.body.position
        for monster in world.monsters():
            deaf = monster.position.distance_to(here) > LOUD_REACH
            if monster.awareness.aware or deaf or world.lurking(monster):
                continue
            monster.awareness.notice(here.point)
            echo.foes.append(monster.eid)
            events.append(MonsterNoticedEvent(monster.eid))

    def turn(self, world: World, echo: EchoState, events: list[BaseEvent]) -> int:
        mods, goal = self.mods(world), echo.aim
        if mods.has(mk.LONG_CON) and HIDDEN in world.hero.status.buffs:
            self._hide(world, 2)
        with EchoScope(world, echo):
            if mods.has(mk.LOADED_SLEEVES):
                self._throw(world, echo, events)
            there = goal is None or echo.body.position.point == goal
            if there or not self.kit.steps.approach(world, goal, FALL_GUY_PACE, events):
                echo.aim = None
                self.kit.steps.strike(world, events)
        return self.stand(echo)

    def _throw(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        """Throw a Kunai at the nearest follower in a clear line."""
        kunai, body = self.kit.abilities.get(KunaiAbility.key), echo.body
        assert isinstance(kunai, KunaiAbility) and body.craft is not None
        foes = AbilityTargeting.visible_within(world, body, kunai.max_range)
        foes = [m for m in foes if m.eid in echo.foes]
        foes.sort(key=lambda m: (m.position.distance_to(body.position), m.eid))
        for foe in foes:
            if kunai.preview(world, body, foe.position.point).valid:
                body.craft.kunai = 1
                kunai.activate(world, body, events, foe.position.point)
                return

    def finished(self, echo: EchoState) -> bool:
        return echo.left <= 0

    def follow(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        LuredFoes.undeceive(world, echo, events)
        buffs = world.hero.status.buffs
        if not echo.spent and HIDDEN not in buffs:
            buffs.pop(AMBUSH, None)
            echo.spent = True

    def end(self, world: World, echo: EchoState, events: list[BaseEvent], fell: bool) -> None:
        if fell and self.mods(world).has(mk.LAST_LAUGH):
            self._laugh(world, echo, events)
        if HIDDEN not in world.hero.status.buffs:
            return
        for monster in world.monsters():
            if monster.awareness.aware and not BossRules.is_boss(monster):
                monster.awareness.forget()

    def _laugh(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        power = BladeVenom.power(self.kit.stats.derive(world.hero))
        poisoned = [m for m in world.monsters() if m.eid in echo.hitters]
        for monster in poisoned:
            self.kit.afflictions.apply_dot(monster, "venom", power, LAUGH_TURNS, events)
        if poisoned:
            world.log("Your Echo laughs. Its blood was poison!", heard=True)

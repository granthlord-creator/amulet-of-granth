"""
Classes or Structs:
    StealthSystem: Rolls whether unaware monsters notice the player each turn.

Purpose:
    This module makes sneaking possible, which a rogue's backstab depends on.
    Most monsters are alert and dogs notice at once, while only rats barely look around.
    Suspicion builds while a monster can see the player, so nobody can linger in plain sight.

Description:
    StealthSystem is called by TimeSystem once per world turn for every unaware monster.
    The chance is perception times visibility and distance, plus suspicion, and pastimes lower it.
    The hover tooltip asks for the same chance, and rolls use the world's own seeded stream.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.constants import ARGUING, SLEEPING, WORKING
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.base_system import BaseSystem
from aog.ecs.echo_scope import EchoScope
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.constants import (
    DISTRACTED_PCT,
    NOTICE_FAR_PCT,
    SIGHT_RADIUS,
    STEALTH_EFFECT_PCT,
    SUSPICION_GAIN_PCT,
    SUSPICION_LOSS,
)
from aog.systems.faith.constants import FORGETFUL
from aog.systems.ranged.constants import BLINDED
from aog.systems.stats_system import StatsSystem


class StealthSystem(BaseSystem):
    def __init__(self, content: ContentRegistry, stats: StatsSystem) -> None:
        super().__init__(content)
        self._stats = stats

    def notice_chance(self, world: World, monster: Entity) -> float:
        """Percent chance that a monster notices the player this turn."""
        player, position = world.player, monster.position
        if "hidden" in player.status.buffs or not world.is_visible(position.x, position.y):
            return 0.0
        if player.position.point in world.fog.tiles or position.point in world.fog.tiles:
            return 0.0
        if BLINDED in monster.status.buffs or FORGETFUL in monster.status.buffs:
            return 0.0
        if position.distance_to(player.position) > SIGHT_RADIUS:
            return 0.0  # Only an Eagle Eye sees this far.
        if self._looks_away(player, monster):
            return 0.0
        mods = self._stats.modifiers.of(player)
        assert monster.monster is not None
        if monster.monster.pastime.kind == SLEEPING:
            if mods.has(mk.FELT_SLIPPERS):
                return 0.0
        elif mods.has(mk.LOUD_SHIRT):
            return 100.0
        perception = self._perception(monster)
        seen = 1 - self._stats.derive(player).stealth * STEALTH_EFFECT_PCT / 10_000
        steps = min(SIGHT_RADIUS, position.distance_to(player.position))
        near = (SIGHT_RADIUS - steps) / (SIGHT_RADIUS - 1)
        distance = NOTICE_FAR_PCT + (100 - NOTICE_FAR_PCT) * near
        return min(100.0, perception * seen * distance / 100 + monster.awareness.suspicion)

    def suspicion_gain(self, world: World, monster: Entity) -> int:
        """Percent added to the chance after each turn in sight; Stealth slows it down."""
        stats = self._stats.derive(world.player)
        slowed = (100 - stats.stealth) * (100 - stats.mods.get(mk.SOFT)) / 100
        return max(1, round(self._perception(monster) * SUSPICION_GAIN_PCT * slowed / 10_000))

    def _perception(self, monster: Entity) -> int:
        assert monster.monster is not None
        perception = self._content.monsters[monster.monster.kind].perception
        perception = ChampionRules.perception(monster, perception)
        if monster.monster.pastime.kind in (SLEEPING, ARGUING):
            return perception * DISTRACTED_PCT // 100
        return perception

    @staticmethod
    def _looks_away(player: Entity, monster: Entity) -> bool:
        """A busy monster looks one way only, so everything behind its back is safe."""
        assert monster.monster is not None
        pastime = monster.monster.pastime
        if pastime.kind != WORKING:
            return False
        dx = player.position.x - monster.position.x
        dy = player.position.y - monster.position.y
        return dx * pastime.facing[0] + dy * pastime.facing[1] < 0

    def watch(self, world: World, events: list[BaseEvent]) -> None:
        """Let every unaware monster look around once."""
        if world.debug is not None and world.debug.frozen_ai:
            return
        for monster in world.monsters():
            awareness = monster.awareness
            if awareness.aware:
                continue
            chance = self.notice_chance(world, monster)
            if chance <= 0:
                awareness.suspicion = max(0, awareness.suspicion - self._forgets(world))
            elif world.rng.random() * 100 < chance:
                awareness.notice(world.player.position.point)
                events.append(MonsterNoticedEvent(monster.eid))
                self._make_a_scene(world, monster, events)
            else:
                awareness.suspicion += self.suspicion_gain(world, monster)
            if not awareness.aware:
                self._look_at_echo(world, monster, events)

    def _make_a_scene(self, world: World, noticer: Entity, events: list[BaseEvent]) -> None:
        """A Dramatic cape shows its wearer to everybody around the one who noticed."""
        reach = self._stats.modifiers.of(world.player).get(mk.DRAMATIC)
        for monster in world.monsters() if reach else ():
            near = monster.position.distance_to(noticer.position) <= reach
            if near and not monster.awareness.aware:
                monster.awareness.notice(world.player.position.point)
                events.append(MonsterNoticedEvent(monster.eid))

    def _forgets(self, world: World) -> int:
        """Suspicion lost each turn out of sight; a Fading cape doubles it."""
        fading = self._stats.modifiers.of(world.player).get(mk.FADING)
        return SUSPICION_LOSS * (100 + fading) // 100

    def _look_at_echo(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        """An Echo can be noticed too, with its own place and its own weaker Stealth."""
        echo = world.echo
        if echo is None or not echo.active or echo.untouchable:
            return
        with EchoScope(world, echo):
            chance = self.notice_chance(world, monster)
            if chance > 0 and world.rng.random() * 100 < chance:
                monster.awareness.notice(echo.body.position.point)
                events.append(MonsterNoticedEvent(monster.eid))

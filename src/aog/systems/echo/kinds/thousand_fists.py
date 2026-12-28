"""
Classes or Structs:
    ThousandFists: The Monk's Echo, which is many copies that strike and kick at once.

Purpose:
    This module turns rewound turns into a burst of blows instead of a repetition.
    One copy for each erased turn jumps to an enemy, hits it and kicks it into the others.
    The enemies crash into each other, get hurt once more and lose a turn.

Description:
    ThousandFists is a class Echo Strategy that does everything in the Echo's first turn.
    The rules move one body from enemy to enemy, and an event for each copy draws the rest.
    KickPlan chooses the targets and the spot before the first blow lands.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.constants import TICK
from aog.core.types import Point
from aog.ecs.echo_scope import EchoScope
from aog.ecs.echo_state import EchoState
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.echo_deed_event import EchoDeedEvent
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.shadow_struck_event import ShadowStruckEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.echo.constants import (
    CRASH_POWER,
    CRASH_TURNS,
    FULL_POWER,
    KICK_REACH,
    MOST_COPIES,
    STAND_TURNS,
)
from aog.systems.echo.echo_rules import ECHO_POWER_PCT
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho
from aog.systems.echo.kinds.kick_plan import KickPlan
from aog.systems.targeting.target_preview import TargetPreview


class ThousandFists(BaseClassEcho):
    key = "monk"

    def _copies(self, world: World, turns: int) -> int:
        return min(MOST_COPIES, turns) + self.mods(world).get(mk.FOURTH_SHADOW)

    def promise(self, world: World, turns: int) -> str:
        if self.question(world):
            return "Click where the enemies should be kicked"
        copies = self._copies(world, turns)
        return f"{copies} copies of you will strike" if copies > 1 else "One copy will strike"

    def greeting(self, world: World, echo: EchoState) -> str:
        return "A thousand fists fall at once!"

    def question(self, world: World) -> str:
        return "Kick them to" if self.mods(world).has(mk.OPEN_PALM) else ""

    def look(self, world: World, tile: Point) -> TargetPreview:
        if not world.game_map.in_bounds(*tile) or not world.is_visible(*tile):
            return TargetPreview(reason="You can't see there")
        if not world.game_map.walkable[tile]:
            return TargetPreview(reason="There is a wall")
        x, y = world.hero.position.point
        if max(abs(tile[0] - x), abs(tile[1] - y)) > KICK_REACH:
            return TargetPreview(reason="Too far away")
        return TargetPreview(area=(tile,), valid=True)

    def best_tile(self, world: World) -> Point | None:
        return KickPlan.spot(world, KickPlan.targets(world, 1 + MOST_COPIES))

    def turn(self, world: World, echo: EchoState, events: list[BaseEvent]) -> int:
        if echo.spent:
            with EchoScope(world, echo):
                self.kit.steps.fight(world, events)
            return self.stand(echo)
        echo.spent, echo.next_turn = True, len(echo.turns)
        targets = KickPlan.targets(world, self._copies(world, len(echo.turns)))
        foes = list({foe.eid: foe for foe in targets}.values())
        spot = echo.aim or KickPlan.spot(world, foes)
        echo.body.echo_pct = FULL_POWER
        for foe in targets:
            self._strike(world, echo, foe, events)
        if len(foes) > 1 and spot is not None:
            self._crash(world, echo, self._kick(world, foes, spot, events), events)
        echo.body.echo_pct = ECHO_POWER_PCT
        if self.mods(world).has(mk.LAST_SHADOW):
            echo.left = STAND_TURNS
        return TICK

    def _strike(
        self, world: World, echo: EchoState, foe: Entity, events: list[BaseEvent]
    ) -> None:
        with EchoScope(world, echo) as state:
            beside = AbilityTargeting.landing_beside(world, state.body, foe, behind=False)
            if beside is not None:
                self.kit.steps.move(world, beside, events)
            events.append(ShadowStruckEvent(*state.body.position.point, foe.eid))
            if foe.alive:
                self.kit.combat.player_attack(world, state.body, foe, events)

    @staticmethod
    def _kick(
        world: World, foes: list[Entity], spot: Point, events: list[BaseEvent]
    ) -> list[Entity]:
        """Send everyone who can fly to the spot, and return those who land there."""
        landed = []
        for foe in [m for m in foes if m.alive and KickPlan.flies(world, m, spot)]:
            start = foe.position.point
            tile = start if start == spot else KickPlan.landing(world, spot)
            if tile is None:
                continue
            landed.append(foe)
            if tile != start:
                foe.position.move_to(*tile)
                events.append(EntityMovedEvent(foe.eid, *start))
        return landed

    def _crash(
        self, world: World, echo: EchoState, landed: list[Entity], events: list[BaseEvent]
    ) -> None:
        """Bodies that land together hurt each other and need a turn to get up."""
        beside = [m for m in world.monsters() if m not in landed and self._near(m, landed)]
        if len(landed) + len(beside) < 2 or not landed:
            return
        world.log("They crash into each other!")
        events.append(EchoDeedEvent(self.key, landed[0].position.point))
        hurt = landed + (beside if self.mods(world).has(mk.COLLAPSE) else [])
        with EchoScope(world, echo) as state:
            for foe in sorted(hurt, key=lambda m: m.eid):
                if foe.alive:
                    self.kit.combat.player_attack(
                        world, state.body, foe, events, CRASH_POWER, plain=True, glancing=True
                    )
        for foe in landed:
            StunRules.stun(self.kit.stats, foe, CRASH_TURNS, events)

    @staticmethod
    def _near(monster: Entity, others: list[Entity]) -> bool:
        return any(monster.position.distance_to(other.position) == 1 for other in others)

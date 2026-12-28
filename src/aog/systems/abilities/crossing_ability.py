"""
Classes or Structs:
    CrossingAbility: Dashes along the Bridge of Light to the Echo and strikes on the way.

Purpose:
    This module lets a Paladin use the beam between them and their Echo as a road.
    Everyone who stands in the light is struck once, however crowded the beam is.
    Each Echo can be crossed to only once, so the moment has to be chosen well.

Description:
    CrossingAbility reads the beam from LightBridge and needs no aim.
    It lands on the free tile of the line that is nearest to the Echo.
    The spent flag of EchoState remembers the use, so a cooldown isn't needed.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.echo_deed_event import EchoDeedEvent
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.light_bridge import LightBridge
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HARM, Fact
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem


class CrossingAbility(BaseAbility):
    key = "crossing"
    display_name = "Crossing"
    summary = "Dash along the beam to your Echo."
    cooldown = 0
    description = (
        "Dash along the beam to your Echo and strike everyone on the way. Once per Echo."
    )
    glyph = "CR"
    icon_color = (255, 226, 130)

    def __init__(self, combat: CombatSystem, stats: StatsSystem, fov: FovSystem) -> None:
        self._combat = combat
        self._stats = stats
        self._fov = fov

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        return (Fact("Damage", forecast.blow(world, player, 1), HARM),)

    def unavailable(self, world: World, player: Entity) -> str | None:
        echo = world.echo
        if player.is_echo or echo is None or not echo.active or LightBridge.of(world) is None:
            return "There is no beam to your Echo"
        if echo.spent:
            return "You have crossed this beam already"
        if "rooted" in player.status.buffs:
            return "You can't move"
        return None if self._landing(world, player) else "There is no room"

    @staticmethod
    def _landing(world: World, player: Entity) -> Point | None:
        """The free tile of the line that is nearest to the Echo."""
        assert world.echo is not None
        line = LightBridge.line(player.position.point, world.echo.body.position.point)
        return next((t for t in reversed(line[1:]) if AbilityTargeting.is_free(world, t)), None)

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        zone, goal, echo = LightBridge.of(world), self._landing(world, player), world.echo
        assert zone is not None and goal is not None and echo is not None
        echo.spent = True
        struck = [m for m in world.monsters() if zone.covers(m.position.point)]
        world.log("You race along the light!")
        events.append(EntityMovedEvent(player.eid, *player.position.point))
        player.position.move_to(*goal)
        events.append(EchoDeedEvent("paladin", goal))
        self._fov.update(world)
        for foe in sorted(struck, key=lambda m: m.eid):
            if foe.alive:
                self._combat.player_attack(world, player, foe, events)
        return self._stats.attack_time(player)

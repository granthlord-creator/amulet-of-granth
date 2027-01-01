"""
Classes or Structs:
    ProjectileSystem: Launches projectiles and flies them tile by tile as time passes.

Purpose:
    This module gives arrows and spells real travel time instead of instant hits.
    A projectile moves a number of tiles per turn, so it can be seen mid-flight and dodged.
    Player shots hit the first monster in their path, and monster shots only hit the player.

Description:
    ProjectileSystem stores Projectile data in the World and spends a time budget to move it.
    TimeSystem calls advance in small time slices, interleaved with monster turns.
    Collisions are resolved by the BaseProjectilePayload Strategy found in the PayloadRegistry.
"""

from __future__ import annotations

import logging

from aog.systems.faith.relic_pace import RelicPace
from aog.systems.traits.modifier_system import ModifierSystem
from aog.core.base_event import BaseEvent
from aog.core.constants import TICK
from aog.core.types import Color, Point
from aog.ecs.echo_state import ECHO_EID
from aog.ecs.entity import Entity
from aog.ecs.projectile import SEEKS, Projectile
from aog.ecs.world import World
from aog.events.projectile_impacted_event import ProjectileImpactedEvent
from aog.events.projectile_launched_event import ProjectileLaunchedEvent
from aog.systems.crafts.shield_of_faith import ShieldOfFaith
from aog.systems.faith.anvil import Anvil
from aog.systems.projectiles.payload_registry import PayloadRegistry

logger = logging.getLogger(__name__)

NO_TARGET = -1


class ProjectileSystem:
    def __init__(
        self, payloads: PayloadRegistry, modifiers: ModifierSystem | None = None
    ) -> None:
        self.payloads = payloads
        self._modifiers = modifiers

    def launch(
        self,
        world: World,
        owner: Entity,
        payload_key: str,
        path: tuple[Point, ...],
        speed: int,
        events: list[BaseEvent],
        *,
        power: int = 0,
        pierce: bool = False,
        max_hits: int = 0,
        color: Color = (255, 255, 255),
        style: str = "bolt",
        data: dict[str, int | str] | None = None,
        origin: Point | None = None,
    ) -> Projectile | None:
        """Put a projectile in flight from the owner, or the origin, along a pre-traced path."""
        if not path:
            return None
        projectile = Projectile(
            pid=world.new_effect_id(),
            owner_eid=owner.eid,
            payload_key=payload_key,
            origin=origin if origin is not None else owner.position.point,
            path=path,
            speed=max(1, speed),
            power=power,
            pierce=pierce,
            max_hits=max_hits,
            color=color,
            style=style,
            data=dict(data or {}),
            held=not owner.is_player,
        )
        world.projectiles.append(projectile)
        ox, oy = projectile.origin
        spell = str(projectile.data.get("spell", ""))
        events.append(
            ProjectileLaunchedEvent(projectile.pid, payload_key, owner.eid, ox, oy, spell)
        )
        return projectile

    @staticmethod
    def release(world: World) -> None:
        """Let hostile shots fly, now that the player has had an action to see them coming."""
        for projectile in world.projectiles:
            projectile.held = False

    def advance(self, world: World, time_units: int, events: list[BaseEvent]) -> None:
        """Fly every projectile for the given time; each tile costs TICK divided by speed."""
        for projectile in list(world.projectiles):
            if projectile.held:
                continue
            projectile.budget += time_units * projectile.speed
            while projectile.budget >= TICK and projectile in world.projectiles:
                projectile.budget -= TICK
                self._step(world, projectile, events)
                if not world.player.alive:
                    return

    def _step(self, world: World, projectile: Projectile, events: list[BaseEvent]) -> None:
        if projectile.finished:
            self._end(world, projectile, events)
            return
        if self._held_back(world, projectile):
            self._end(world, projectile, events, landed=False)
            return
        projectile.index += 1
        x, y = projectile.point
        target = self._victim_at(world, projectile, x, y)
        if target is not None:
            projectile.hit_eids.append(target.eid)
            events.append(
                ProjectileImpactedEvent(
                    projectile.pid,
                    projectile.payload_key,
                    x,
                    y,
                    target.eid,
                    projectile.color,
                    str(projectile.data.get("spell", "")),
                )
            )
            payload = self.payloads.get(projectile.payload_key)
            if payload is not None:
                payload.on_hit(world, projectile, target, events)
            else:
                logger.warning("no payload %r", projectile.payload_key)
            if projectile.stopped:
                self._end(world, projectile, events)
                return
        if projectile.finished:
            self._end(world, projectile, events)

    @staticmethod
    def _held_back(world: World, projectile: Projectile) -> bool:
        """Whether an anvil or a Shield of Faith stops this shot before its next tile."""
        if projectile.path[projectile.index + 1] in Anvil.spots(world):
            return True
        if projectile.owner_eid in (world.hero.eid, ECHO_EID):
            return False
        ahead = projectile.path[projectile.index + 1]
        if not ShieldOfFaith.blocks(world, projectile.origin, ahead):
            return False
        world.log("A shot breaks against the light.", heard=True)
        return True

    @staticmethod
    def _victim_at(world: World, projectile: Projectile, x: int, y: int) -> Entity | None:
        if projectile.owner_eid in (world.hero.eid, ECHO_EID):
            foes = world.monsters()
        else:
            foes = world.party()
        wanted = projectile.data.get(SEEKS)
        if wanted is not None:
            foes = [foe for foe in foes if foe.eid == wanted]
        for foe in foes:
            if foe.position.point == (x, y) and foe.eid not in projectile.hit_eids:
                return foe
        return None

    def _end(
        self,
        world: World,
        projectile: Projectile,
        events: list[BaseEvent],
        landed: bool = True,
    ) -> None:
        """Take the shot off the map; one that never landed doesn't do anything there."""
        if projectile not in world.projectiles:
            return
        world.projectiles.remove(projectile)
        x, y = projectile.point
        if not projectile.hit_eids or projectile.pierce:
            events.append(
                ProjectileImpactedEvent(
                    projectile.pid,
                    projectile.payload_key,
                    x,
                    y,
                    NO_TARGET,
                    projectile.color,
                    str(projectile.data.get("spell", "")),
                )
            )
        hostile = projectile.owner_eid not in (world.hero.eid, ECHO_EID)
        if hostile and not projectile.hit_eids and self._modifiers is not None:
            RelicPace.missed(world, self._modifiers.of(world.hero))
        payload = self.payloads.get(projectile.payload_key)
        if payload is not None and landed:
            payload.on_end(world, projectile, (x, y), events)

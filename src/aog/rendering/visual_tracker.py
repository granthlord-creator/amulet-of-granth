"""
Classes or Structs:
    VisualTracker: Keeps one EntityVisual per living entity in step with the world.

Purpose:
    This module makes movement on screen smooth.
    New entities get a visual and dead ones lose theirs after every turn.
    Each frame the visuals ease towards the real positions and their knockback fades.

Description:
    VisualTracker holds a dictionary of EntityVisual objects keyed by entity id.
    The sync method adds and removes visuals, and snap places them exactly, for a new floor.
    The update method moves figures at an even walk, or eases still pictures, and lets offsets and
    hit flashes fade.
"""

from __future__ import annotations

import math

from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.rendering.entity_visual import EntityVisual
from aog.rendering.projectile_art import from_a_bow
from aog.rendering.puppets import Motion

EASE_RATE = 20.0
DAMPING_RATE = 14.0
# How long the fall of the hero is seen before the death screen covers it.
LAST_SIGHT = 0.9
# A walking figure never moves slower than this, so its steps stay even until it arrives.
WALK_RATE, WALK_PACE = 7.0, 4.2
HURRY = 14.0


class VisualTracker:
    def __init__(self) -> None:
        self.visuals: dict[int, EntityVisual] = {}
        self._fallen_for = 0.0
        # Whether figures walk and swing, or glide as still pictures.
        self.lively = True

    def get(self, eid: int) -> EntityVisual | None:
        return self.visuals.get(eid)

    def clear(self) -> None:
        self.visuals.clear()

    def sync(self, world: World, snap: bool = False) -> None:
        alive = set()
        echo = [world.echo.body] if world.echo is not None else []
        for entity in (*world.entities, *echo):
            lies = self.lively and entity is world.player
            if not entity.alive and not lies:
                continue
            alive.add(entity.eid)
            if snap or entity.eid not in self.visuals:
                self.visuals[entity.eid] = EntityVisual(
                    float(entity.position.x), float(entity.position.y)
                )
            if entity.alive:
                self._attend(world, entity)
        for eid in list(self.visuals):
            if eid not in alive:
                del self.visuals[eid]

    def _attend(self, world: World, entity: Entity) -> None:
        """Whoever hunts the hero looks at the hero."""
        act = self.visuals[entity.eid].act
        act.rise()
        if entity.monster is not None and entity.awareness.aware:
            act.face(world.player.position.x - entity.position.x)

    @staticmethod
    def _bows_drawn(world: World) -> dict[int, Projectile]:
        """Arrows that wait for the next turn, by the archer who holds them on the string."""
        return {
            shot.owner_eid: shot
            for shot in world.projectiles
            if shot.held and from_a_bow(shot.payload_key, str(shot.data.get("spell", "")))
        }

    def on_strings(self, world: World) -> set[int]:
        """Arrows that are seen on a drawn bow and need no picture of their own."""
        if not self.lively:
            return set()
        return {
            shot.pid
            for eid, shot in self._bows_drawn(world).items()
            if eid in self.visuals and self.visuals[eid].act.motion is Motion.AIM
        }

    def hero_falling(self, world: World) -> bool:
        """Whether the hero has just died and is still going down."""
        return self.lively and not world.player.alive and self._fallen_for < LAST_SIGHT

    def place(self, eid: int, x: int, y: int) -> None:
        visual = self.visuals.get(eid)
        if visual is not None:
            visual.px, visual.py = float(x), float(y)

    def update(self, world: World, dt: float, rate: float = 1.0) -> None:
        """Rate speeds up movement only; hit flashes keep their length."""
        k = min(1.0, dt * rate * EASE_RATE)
        self._fallen_for = 0.0 if world.player.alive else self._fallen_for + dt * rate
        damping = max(0.0, 1 - dt * rate * DAMPING_RATE)
        drawn = self._bows_drawn(world)
        for eid, visual in self.visuals.items():
            visual.act.aim(eid in drawn)
            if eid in drawn:
                visual.act.face(drawn[eid].path[-1][0] - drawn[eid].origin[0])
            position = world.entity(eid).position
            dx, dy = position.x - visual.px, position.y - visual.py
            share = self._walked(math.hypot(dx, dy), dt * rate) if self.lively else k
            visual.px += dx * share
            visual.py += dy * share
            visual.act.travel(dx * share, dy * share)
            visual.act.advance(dt * rate)
            visual.ox *= damping
            visual.oy *= damping
            visual.rest(dt)

    @staticmethod
    def _walked(distance: float, dt: float) -> float:
        """The share of the way that is done in this frame; whoever lags behind hurries."""
        if distance <= 0:
            return 1.0
        pace = max(WALK_PACE, distance * WALK_RATE) + max(0.0, distance - 1) * HURRY
        return min(1.0, pace * dt / distance)

    def by_depth(self) -> list[tuple[int, EntityVisual]]:
        return sorted(self.visuals.items(), key=lambda item: item[1].py)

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
    The update method eases positions, damps offsets and counts down hit flashes.
"""

from __future__ import annotations

from aog.ecs.world import World
from aog.rendering.entity_visual import EntityVisual

EASE_RATE = 20.0
DAMPING_RATE = 14.0


class VisualTracker:
    def __init__(self) -> None:
        self.visuals: dict[int, EntityVisual] = {}

    def get(self, eid: int) -> EntityVisual | None:
        return self.visuals.get(eid)

    def clear(self) -> None:
        self.visuals.clear()

    def sync(self, world: World, snap: bool = False) -> None:
        alive = set()
        echo = [world.echo.body] if world.echo is not None else []
        for entity in (*world.entities, *echo):
            if not entity.alive:
                continue
            alive.add(entity.eid)
            if snap or entity.eid not in self.visuals:
                self.visuals[entity.eid] = EntityVisual(
                    float(entity.position.x), float(entity.position.y)
                )
        for eid in list(self.visuals):
            if eid not in alive:
                del self.visuals[eid]

    def place(self, eid: int, x: int, y: int) -> None:
        visual = self.visuals.get(eid)
        if visual is not None:
            visual.px, visual.py = float(x), float(y)

    def update(self, world: World, dt: float, rate: float = 1.0) -> None:
        """Rate speeds up movement only; hit flashes keep their length."""
        k = min(1.0, dt * rate * EASE_RATE)
        damping = max(0.0, 1 - dt * rate * DAMPING_RATE)
        for eid, visual in self.visuals.items():
            position = world.entity(eid).position
            visual.px += (position.x - visual.px) * k
            visual.py += (position.y - visual.py) * k
            visual.ox *= damping
            visual.oy *= damping
            visual.flash = max(0.0, visual.flash - dt)

    def by_depth(self) -> list[tuple[int, EntityVisual]]:
        return sorted(self.visuals.items(), key=lambda item: item[1].py)

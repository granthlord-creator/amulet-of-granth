"""
Classes or Structs:
    FeedbackContext: Shared presentation services handed to the feedback observers.

Purpose:
    This module bundles what an observer needs to show an event on the screen.
    Passing one context keeps the constructors of the observers short.
    It also owns small shared helpers for places and creatures.

Description:
    FeedbackContext is a slotted dataclass used for constructor Dependency Injection.
    The entity, center and anchor helpers find creatures in the current world.
    Seen tells whether a tile is in view, so hidden magic stays hidden.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.effects.banner import Banner
from aog.effects.effects_layer import EffectsLayer
from aog.effects.element_style_book import ElementStyleBook
from aog.effects.impact_tracker import ImpactTracker
from aog.effects.item_notice import ItemNotice
from aog.effects.vfx import Anchor, EffectStage
from aog.effects.world_source_protocol import WorldSourceProtocol
from aog.rendering.camera import Camera
from aog.rendering.projectile_tracker import ProjectileTracker
from aog.rendering.visual_tracker import VisualTracker


@dataclass(slots=True)
class FeedbackContext:
    source: WorldSourceProtocol
    effects: EffectsLayer
    impact: ImpactTracker
    visuals: VisualTracker
    banner: Banner
    notice: ItemNotice
    styles: ElementStyleBook
    stage: EffectStage
    shots: ProjectileTracker

    def entity(self, eid: int) -> Entity:
        return self.source.world.entity(eid)

    def center(self, eid: int) -> tuple[float, float]:
        position = self.entity(eid).position
        return Camera.tile_center(position.x, position.y)

    def anchor(self, eid: int) -> Anchor:
        return Anchor(*self.center(eid), eid)

    def seen(self, tile: Point) -> bool:
        world = self.source.world
        return world.game_map.in_bounds(*tile) and bool(world.visible[tile])

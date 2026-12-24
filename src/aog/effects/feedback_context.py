"""
Classes or Structs:
    FeedbackContext: Bundle of everything an event feedback class needs to draw effects.

Purpose:
    This module wires the feedback classes to the effect stores with one argument.
    Every feedback class needs the world, the effects layer, the impact timers and the visuals.
    Passing a single bundle keeps their constructors short and alike.

Description:
    FeedbackContext is a slotted dataclass created once per game session on the main thread.
    The center method turns an entity id into the pixel centre of its tile.
    The entity method looks an entity up in the current world from the WorldSourceProtocol.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.ecs.entity import Entity
from aog.effects.banner import Banner
from aog.effects.effects_layer import EffectsLayer
from aog.effects.element_style_book import ElementStyleBook
from aog.effects.impact_tracker import ImpactTracker
from aog.effects.item_notice import ItemNotice
from aog.effects.world_source_protocol import WorldSourceProtocol
from aog.rendering.camera import Camera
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

    def entity(self, eid: int) -> Entity:
        return self.source.world.entity(eid)

    def center(self, eid: int) -> tuple[float, float]:
        position = self.entity(eid).position
        return Camera.tile_center(position.x, position.y)

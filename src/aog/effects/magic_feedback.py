"""
Classes or Structs:
    MagicFeedback: Shows shrieks, fog, teleports, level-ups and victory.

Purpose:
    This module gives magical and milestone moments their own big effects.
    Noise scrolls shake the screen, fog billows out and teleports flash at both ends.
    Level-ups and victory get a banner across the screen.

Description:
    MagicFeedback implements the Observer pattern by subscribing to magic events on the EventBus.
    Teleports also snap the entity's visual to its new tile so it does not slide across the map.
    It only touches visual state on the main thread, never the simulation.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.effects.ability_feedback import SHADOWSTEP, SMOKE_BOMB
from aog.effects.constants import FOG_COLOR, LEVEL_FLASH, TELEPORT_FLASH
from aog.effects.feedback_context import FeedbackContext
from aog.effects.particle_styles import MAGIC
from aog.effects.vfx import Anchor
from aog.events.entity_teleported_event import EntityTeleportedEvent
from aog.events.fog_released_event import FogReleasedEvent
from aog.events.game_won_event import GameWonEvent
from aog.events.level_gained_event import LevelGainedEvent
from aog.events.noise_shrieked_event import NoiseShriekedEvent
from aog.rendering.camera import Camera
from aog.rendering.constants import GOLD, PURPLE, RED

LEVEL_BANNER_TIME = 2.5
VICTORY_BANNER_TIME = 6.0

WIND_STEP = "wind_step"


class MagicFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(NoiseShriekedEvent, self.on_noise),
            bus.subscribe(FogReleasedEvent, self.on_fog),
            bus.subscribe(EntityTeleportedEvent, self.on_teleport),
            bus.subscribe(LevelGainedEvent, self.on_level),
            bus.subscribe(GameWonEvent, self.on_won),
        ]

    def on_noise(self, event: NoiseShriekedEvent) -> None:
        cx, cy = self._c.center(event.eid)
        for i in range(3):
            self._c.effects.ring(cx, cy, 0.3 - i * 0.06)
        self._c.impact.add_shake(0.5)
        self._c.effects.text(cx, cy - 30, "SHRIEK!", RED, 34, 1.0)

    def on_fog(self, event: FogReleasedEvent) -> None:
        cx, cy = Camera.tile_center(*event.tile) if event.tile else self._c.center(event.eid)
        self._c.effects.burst(cx, cy, FOG_COLOR, 40, 120, size=5, life=0.9)
        if event.tile is not None:
            self._c.stage.play(SMOKE_BOMB, target=Anchor(cx, cy))

    def on_teleport(self, event: EntityTeleportedEvent) -> None:
        fx = self._c.effects
        cx, cy = Camera.tile_center(event.from_x, event.from_y)
        stage, position = self._c.stage, self._c.entity(event.eid).position
        if stage.notes.act in self._c.source.world.content.spells:
            # Winds carry the caster: the storm is drawn where the step began and where it ends.
            self._c.visuals.place(event.eid, position.x, position.y)
            if stage.notes.act == WIND_STEP:
                stage.play(WIND_STEP, Anchor(cx, cy), self._c.anchor(event.eid))
            return
        if stage.notes.act == SHADOWSTEP:
            self._c.visuals.place(event.eid, position.x, position.y)
            for spot in (Anchor(cx, cy), self._c.anchor(event.eid)):
                stage.play(SHADOWSTEP, target=spot)
            return
        fx.burst(cx, cy, PURPLE, 30, 200, size=3, life=0.6, style=MAGIC)
        fx.flash(cx, cy, TELEPORT_FLASH, 4.0, 0.35)
        self._c.visuals.place(event.eid, position.x, position.y)
        cx, cy = self._c.center(event.eid)
        fx.burst(cx, cy, PURPLE, 30, 200, size=3, life=0.6, style=MAGIC)
        fx.ring(cx, cy, 0.3)
        fx.flash(cx, cy, TELEPORT_FLASH, 5.0, 0.45)

    def on_level(self, event: LevelGainedEvent) -> None:
        cx, cy = self._c.center(event.eid)
        self._c.effects.ring(cx, cy, 0.3)
        self._c.effects.burst(cx, cy, GOLD, 40, 220, size=3, life=0.9, style=MAGIC)
        self._c.effects.flash(cx, cy, LEVEL_FLASH, 8.0, 0.9)
        self._c.banner.show(f"LEVEL {event.level}!", LEVEL_BANNER_TIME)

    def on_won(self, event: GameWonEvent) -> None:
        world = self._c.source.world
        place = world.content.branch_name(world.floor).upper()
        self._c.banner.show(f"THE {place} ARE CONQUERED", VICTORY_BANNER_TIME)

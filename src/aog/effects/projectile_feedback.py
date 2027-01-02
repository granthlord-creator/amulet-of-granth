"""
Classes or Structs:
    ProjectileFeedback: Observer for missiles, bombs and zones.

Purpose:
    This observer shows missiles flying and what happens where they land.
    The rules move a missile many tiles at once, so its journey is replayed here first.
    It also tells the other observers how long the flight takes, so numbers wait for it.

Description:
    ProjectileFeedback listens to launches, impacts, explosions and new zones.
    A missile starts where it was drawn last, or at its origin when it was never drawn.
    Zones without a drawing of their own still get a few sparks.
"""

from __future__ import annotations

import math

from aog.core.event_bus import EventBus
from aog.core.types import Color, Point
from aog.effects.color_math import dimmed
from aog.effects.constants import FLASH_SHARE, SPARK
from aog.effects.feedback_context import FeedbackContext
from aog.effects.particle_styles import MAGIC, SPARK_STREAK
from aog.effects.vfx import Anchor
from aog.effects.vfx.anchor import NOBODY
from aog.effects.vfx.constants import FLIGHT_LIMIT, FLIGHT_PACE, LINE
from aog.effects.vfx.flight import Spot
from aog.effects.vfx.hit_notes import HitNotes
from aog.events.bomb_exploded_event import BombExplodedEvent
from aog.events.projectile_impacted_event import ProjectileImpactedEvent
from aog.events.projectile_launched_event import ProjectileLaunchedEvent
from aog.events.zone_created_event import ZoneCreatedEvent
from aog.rendering.camera import Camera
from aog.rendering.constants import TILE
from aog.rendering.entity_visual import EntityVisual
from aog.rendering.hero_pose import HeroPose
from aog.rendering.projectile_art import from_a_bow, projectile_art
from aog.rendering.puppets import Motion
from aog.rendering.puppets.constants import BOW_LEAD
from aog.systems.crafts.constants import HOLY_GROUNDS, KUNAI_PAYLOAD, PLAIN_ZONES, WIDE_ART
from aog.systems.ranged.ammo_payload import BOLT_PAYLOAD
from aog.systems.spells.constants import ZONE_EFFECT

ZONE_PARTICLES = 4
BLAST_SHAKE = 0.4
BOMB = "bomb"
SPARE_LAUNCHES = 32
# These sheets show a wound where they land, which is only right when somebody was hurt.
WOUNDING_ART = frozenset({"goblin_arrow", "bone_arrow", "orc_chain"})
# Whether a missile wounds is known only after all events of the action were heard.
NEXT_FRAME = 0.001
# A Holy Ground with more tiles than this was laid with Wide Blessing.
SMALL_GROUND = 9
DRAWN_ZONES = frozenset({ZONE_EFFECT}) | HOLY_GROUNDS | PLAIN_ZONES


class ProjectileFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self._launches: dict[int, tuple[Spot, int]] = {}
        self._drawing: dict[int, float] = {}
        self.subscriptions = [
            bus.subscribe(ProjectileLaunchedEvent, self.on_launch),
            bus.subscribe(ProjectileImpactedEvent, self.on_impact),
            bus.subscribe(ZoneCreatedEvent, self.on_zone),
            bus.subscribe(BombExplodedEvent, self.on_bomb),
        ]

    def on_launch(self, event: ProjectileLaunchedEvent) -> None:
        c = self._c
        if len(self._launches) > len(c.source.world.projectiles) + SPARE_LAUNCHES:
            self._launches.clear()
            self._drawing.clear()
        origin = Camera.tile_center(event.x, event.y)
        self._launches[event.pid] = (origin, event.owner_eid)
        visual = c.visuals.get(event.owner_eid)
        spell = c.source.world.content.spells.get(event.spell)
        thrown = event.payload_key == KUNAI_PAYLOAD
        if from_a_bow(event.payload_key, event.spell):
            self._draw_bow(event, visual)
        elif visual is not None and (spell is not None or thrown):
            visual.strike_pose(HeroPose.THROW if spell is None else HeroPose.CAST)
        elif visual is not None:
            bolt = event.payload_key == BOLT_PAYLOAD
            visual.act.start(Motion.SHOOT if bolt else Motion.THROW)
        if spell is not None and c.seen((event.x, event.y)):
            c.stage.play(f"cast_{spell.schools[0]}", c.anchor(event.owner_eid))

    def _draw_bow(self, event: ProjectileLaunchedEvent, visual: EntityVisual | None) -> None:
        """An arrow leaves once the string was pulled; waiting ones are aimed by the tracker."""
        shots = self._c.source.world.projectiles
        held = any(shot.pid == event.pid and shot.held for shot in shots)
        if visual is None or held or not self._c.visuals.lively:
            return
        visual.act.start(Motion.BOW)
        self._drawing[event.pid] = BOW_LEAD
        self._c.shots.hold(event.pid, BOW_LEAD)

    def on_impact(self, event: ProjectileImpactedEvent) -> None:
        c, stage = self._c, self._c.stage
        end = Camera.tile_center(event.x, event.y)
        origin, owner = self._launches.get(event.pid, (end, NOBODY))
        start = c.shots.last(event.pid) or origin
        drawing = self._drawing.get(event.pid, 0.0) if c.shots.waiting(event.pid) else 0.0
        archer = c.visuals.get(owner) if event.pid in self._launches else None
        if archer is not None:
            archer.act.face(end[0] - origin[0])
        key = projectile_art(event.payload_key, event.spell)
        sheet = stage.book.get(key)
        tiles = math.hypot(end[0] - start[0], end[1] - start[1]) / TILE
        if sheet is not None and sheet.of(LINE):
            self._line(event, start, end, tiles)
            return
        travel = min(FLIGHT_LIMIT, tiles * FLIGHT_PACE)
        if event.target_eid >= 0:
            stage.notes.arrivals[event.target_eid] = drawing + travel
        elif event.spell:
            stage.notes.travels[event.spell] = travel
        if not c.seen((event.x, event.y)):
            return
        stage.fly(event.pid, key, start, end, travel, delay=drawing)
        notes = stage.notes
        stage.later(
            max(drawing + travel, NEXT_FRAME),
            lambda: self._land(event, key, end, owner, notes),
        )

    def _land(
        self,
        event: ProjectileImpactedEvent,
        key: str,
        end: Spot,
        owner: int,
        notes: HitNotes,
    ) -> None:
        c = self._c
        shooter = c.anchor(owner) if c.visuals.get(owner) is not None else None
        spell = c.source.world.content.spells.get(event.spell)
        if spell is None:
            c.effects.burst(*end, SPARK, 5, 240, size=2, life=0.2, style=SPARK_STREAK)
        burst = spell.burst if spell is not None else 0
        c.effects.flash(*end, dimmed(event.color, FLASH_SHARE), 4.0 + burst, 0.4)
        if burst:
            c.impact.at_least_shake(BLAST_SHAKE)
        clean = key in WOUNDING_ART and not notes.wounded(event.target_eid, owner)
        c.stage.play(key, shooter, Anchor(*end), bloodless=clean)

    def _line(
        self, event: ProjectileImpactedEvent, start: Spot, end: Spot, tiles: float
    ) -> None:
        """A beam hits its victims one after another and is drawn once, when it stops."""
        c, stage = self._c, self._c.stage
        sheet = stage.book.get(event.spell)
        assert sheet is not None
        if event.target_eid >= 0:
            stage.notes.arrivals[event.target_eid] = sheet.reach_delay + tiles * sheet.pace
            return
        stage.beam(event.spell, Anchor(*start), end)
        middle = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        c.effects.flash(*middle, dimmed(event.color, FLASH_SHARE), 4.0 + tiles / 2, 0.6)

    def on_bomb(self, event: BombExplodedEvent) -> None:
        wait = self._c.stage.notes.travels.get(BOMB, 0.0)
        point: Point = (event.x, event.y)
        if self._c.seen(point):
            self._c.stage.later(wait, lambda: self._blast(point, event.radius, event.color))

    def _blast(self, point: Point, radius: int, color: Color) -> None:
        c, end = self._c, Camera.tile_center(*point)
        c.stage.play(BOMB, target=Anchor(*end))
        c.effects.flash(*end, dimmed(color, FLASH_SHARE), radius + 5.0, 0.55)
        c.impact.at_least_shake(BLAST_SHAKE)

    def on_zone(self, event: ZoneCreatedEvent) -> None:
        if event.effect_key in HOLY_GROUNDS and len(event.tiles) > SMALL_GROUND:
            self._c.stage.play(WIDE_ART, target=Anchor(*Camera.tile_center(*self._middle(event))))
        if event.effect_key in DRAWN_ZONES:
            return
        styles = self._c.styles.of(event.color) or (MAGIC,)
        for x, y in event.tiles:
            cx, cy = Camera.tile_center(x, y)
            for style in styles:
                self._c.effects.burst(
                    cx,
                    cy,
                    event.color,
                    ZONE_PARTICLES,
                    70,
                    size=3,
                    life=0.7,
                    style=style,
                    spread=14,
                )

    def _middle(self, event: ZoneCreatedEvent) -> Point:
        """Where the ground was laid, even when walls cut off a part of it."""
        zone = next((z for z in self._c.source.world.zones if z.zid == event.zid), None)
        if zone is None:
            return event.tiles[len(event.tiles) // 2]
        return int(zone.data["x"]), int(zone.data["y"])

"""
Classes or Structs:
    AmbientEmitter: Fills the air with ash, embers, spell trails and the breath of magic.

Purpose:
    This module keeps the picture alive while the player is thinking.
    Ash drifts through the halls, torches spit embers and burning creatures really burn.
    Trails and rising flames also make dangerous spells easier to read.

Description:
    AmbientEmitter spawns particles on the shared EffectsLayer once per frame.
    Rates are per second, and a random share decides fractions, so frame rate does not matter.
    It only looks at visible tiles, uses the cosmetic random stream and never changes the world.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.world import World
from aog.effects.effects_layer import EffectsLayer
from aog.effects.element_style_book import ElementStyleBook
from aog.effects.particle_style import ParticleStyle
from aog.effects.particle_styles import (
    BUBBLE,
    DRIFT_STYLES,
    EMBER,
    EMBER_MOTE,
    GORE,
    MAGIC,
    SHARD,
    SMOKE,
)
from aog.effects.projectile_glow import shines
from aog.rendering.ailments import Ailments
from aog.rendering.camera import Camera
from aog.rendering.constants import TILE
from aog.rendering.lighting.light_fixture import FixtureKind, LightFixture
from aog.rendering.lighting.light_mood import LightMood
from aog.rendering.projectile_tracker import ProjectileTracker
from aog.rendering.visual_tracker import VisualTracker
from aog.systems.constants import SIGHT_RADIUS
from aog.systems.crafts.constants import PLAIN_ZONES

MAX_PARTICLES = 420
DRIFT_RATE = 34.0
WARM_SHARE, WARM_SHARE_DEEP = 0.12, 0.45
TORCH_RATE = 3.0
SMOULDER_RATE = 1.2
ZONE_RATE = 3.0
TRAIL_RATE = 55.0
BODY_RATE = 16.0


class AmbientEmitter:
    def __init__(self, effects: EffectsLayer, styles: ElementStyleBook) -> None:
        self._fx = effects
        self._styles = styles

    def update(
        self,
        dt: float,
        world: World,
        visuals: VisualTracker,
        shots: ProjectileTracker,
        fixtures: tuple[LightFixture, ...],
        mood: LightMood,
    ) -> None:
        if len(self._fx.particles.active) > MAX_PARTICLES:
            return
        self._drift(dt, world, mood)
        self._fixtures(dt, world, fixtures)
        self._zones(dt, world)
        self._trails(dt, world, shots)
        self._bodies(dt, world, visuals)

    def _count(self, rate: float, dt: float) -> int:
        amount = rate * dt
        return int(amount) + (self._fx.rng.random() < amount % 1)

    @staticmethod
    def _seen(world: World, point: Point) -> bool:
        return world.game_map.in_bounds(*point) and bool(world.visible[point])

    def _drift(self, dt: float, world: World, mood: LightMood) -> None:
        rng, (px, py) = self._fx.rng, world.player.position.point
        cool, warm = DRIFT_STYLES.get(mood.drift, DRIFT_STYLES["ash"])
        share = WARM_SHARE + (WARM_SHARE_DEEP - WARM_SHARE) * mood.depth
        for _ in range(self._count(DRIFT_RATE, dt)):
            tile = (
                px + rng.randint(-SIGHT_RADIUS, SIGHT_RADIUS),
                py + rng.randint(-SIGHT_RADIUS, SIGHT_RADIUS),
            )
            if self._seen(world, tile):
                style = warm if rng.random() < share else cool
                self._mote(tile, style, rng.uniform(2.2, 4.2), 9.0)

    def _mote(self, tile: Point, style: ParticleStyle, life: float, speed: float) -> None:
        rng = self._fx.rng
        self._fx.particles.spawn(
            (tile[0] + rng.random()) * TILE,
            (tile[1] + rng.random()) * TILE,
            rng.uniform(-speed, speed) + 5.0,
            rng.uniform(-speed, speed),
            life,
            (255, 255, 255),
            2,
            style.gravity,
            style,
        )

    def _fixtures(self, dt: float, world: World, fixtures: tuple[LightFixture, ...]) -> None:
        for fixture in fixtures:
            if not world.visible[fixture.x, fixture.y]:
                continue
            cx, cy = Camera.tile_center(fixture.x, fixture.y)
            if fixture.kind is FixtureKind.TORCH:
                for _ in range(self._count(TORCH_RATE, dt)):
                    self._puff(cx, cy - 12, EMBER, 4, 0.9, 2, 14)
                if self._count(TORCH_RATE / 2, dt):
                    self._puff(cx, cy - 18, SMOKE, 2, 1.1, 3, 6)
            elif fixture.kind is FixtureKind.EMBERS:
                for _ in range(self._count(SMOULDER_RATE, dt)):
                    self._puff(cx, cy, EMBER_MOTE, 9, 1.6, 2, 8)

    def _zones(self, dt: float, world: World) -> None:
        for zone in world.zones:
            if zone.effect_key in PLAIN_ZONES:
                continue
            styles = self._styles.of(zone.color) or (MAGIC,)
            for tile in zone.tiles:
                if self._seen(world, tile):
                    cx, cy = Camera.tile_center(*tile)
                    for _ in range(self._count(ZONE_RATE, dt)):
                        style = self._fx.rng.choice(styles)
                        self._puff(cx, cy + 6, style, 13, 0.8, 3, 16, zone.color)

    def _trails(self, dt: float, world: World, shots: ProjectileTracker) -> None:
        for projectile in world.projectiles:
            if not self._seen(world, projectile.point) or not shines(projectile, world.content):
                continue
            x, y = shots.position(projectile)
            styles = self._styles.of(projectile.color) or (MAGIC,)
            for _ in range(self._count(TRAIL_RATE, dt)):
                self._puff(x, y, self._fx.rng.choice(styles), 5, 0.45, 3, 26, projectile.color)

    def _bodies(self, dt: float, world: World, visuals: VisualTracker) -> None:
        for eid, visual in visuals.visuals.items():
            entity = world.entity(eid)
            if not self._seen(world, entity.position.point):
                continue
            status = entity.status
            cx, cy = Camera.tile_center(visual.px, visual.py)
            if "burn" in status.dots:
                for _ in range(self._count(BODY_RATE, dt)):
                    self._puff(cx, cy + 4, EMBER, 10, 0.6, 4, 16)
            if Ailments.poisoned(entity):
                for _ in range(self._count(BODY_RATE / 3, dt)):
                    self._puff(cx, cy, BUBBLE, 9, 0.8, 2, 8)
            if Ailments.bleeding(entity):
                for _ in range(self._count(BODY_RATE / 4, dt)):
                    self._puff(cx, cy + 4, GORE, 8, 0.45, 2, 10)
            if status.buffs.get("frozen", 0) > 0:
                for _ in range(self._count(BODY_RATE / 3, dt)):
                    self._puff(cx, cy - 6, SHARD, 12, 0.5, 2, 6)

    def _puff(
        self,
        x: float,
        y: float,
        style: ParticleStyle,
        spread: float,
        life: float,
        size: int,
        speed: float,
        color: tuple[int, int, int] = (255, 255, 255),
    ) -> None:
        rng = self._fx.rng
        self._fx.particles.spawn(
            x + rng.uniform(-spread, spread),
            y + rng.uniform(-spread, spread) * 0.6,
            rng.uniform(-speed, speed),
            rng.uniform(-speed, speed) - style.lift * 0.5,
            life * rng.uniform(0.6, 1.0),
            color,
            size,
            style.gravity,
            style,
        )

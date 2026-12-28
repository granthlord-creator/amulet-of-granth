"""
Classes or Structs:
    EntityRenderer: Draws the player and visible monsters with shadows, bobbing and health bars.

Purpose:
    This module puts the living things on screen.
    Entities are drawn back to front so nearer ones overlap farther ones.
    Hurt monsters show a small health bar, and anything just hit flashes white.

Description:
    EntityRenderer reads EntityVisual positions from the VisualTracker and sprites from the
    SpriteAtlas.
    The player's sprite is built from the class tunic, the race's skin and the gear worn.
    The Echo is a see-through blue copy, and anything out of sight is skipped.
"""

from __future__ import annotations

import math

import pygame

from aog.content.constants import SLEEPING
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.effects.echo_palette import palette_of
from aog.rendering.ailments import Ailments, CoatRenderer, WoundRenderer
from aog.rendering.constants import RED, TILE
from aog.rendering.entity_visual import FLASH_TIME, EntityVisual
from aog.rendering.hero_pose import HeroPose
from aog.rendering.sprites.flask_sprite import FlaskSprite
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.rendering.visual_tracker import VisualTracker
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.stats_system import StatsSystem

HEALTH_BACK = (40, 0, 0)
ECHO_TINT_FLOOR, ECHO_ALPHA, ECHO_GLOW_SHARE = 96, 205, 0.3
FLINCH_ALPHA = 215


class EntityRenderer:
    def __init__(self, atlas: SpriteAtlas, stats: StatsSystem) -> None:
        self._atlas = atlas
        self._stats = stats
        self._coats = CoatRenderer()

    def sprites_for(
        self, world: World, entity: Entity, pose: HeroPose = HeroPose.STAND
    ) -> tuple[pygame.Surface, pygame.Surface]:
        if entity.is_echo and world.echo is not None and world.echo.recipe:
            return FlaskSprite.pictures(tuple(world.echo.recipe))
        if entity.is_player:
            progression = entity.progression
            tunic = world.content.classes[progression.class_key].tunic
            skin = world.content.races[progression.race_key].skin
            sprites = self._atlas.player(dict(entity.equipment.slots), tunic, skin, pose)
            return self._ghostly(sprites, progression.class_key) if entity.is_echo else sprites
        return self._atlas.monster(entity.monster.kind)

    @staticmethod
    def _ghostly(
        sprites: tuple[pygame.Surface, pygame.Surface], class_key: str
    ) -> tuple[pygame.Surface, pygame.Surface]:
        """The player's sprite as see-through sand in the color of the class."""
        ghost = sprites[0].convert_alpha()
        look = palette_of(class_key)
        tint = [max(ECHO_TINT_FLOOR, channel) for channel in look.color]
        glow = [int(channel * ECHO_GLOW_SHARE) for channel in look.shine]
        ghost.fill((*tint, ECHO_ALPHA), special_flags=pygame.BLEND_RGBA_MULT)
        ghost.fill((*glow, 0), special_flags=pygame.BLEND_RGBA_ADD)
        return ghost, sprites[1]

    @staticmethod
    def _foot(
        entity: Entity, visual: EntityVisual, offset: tuple[int, int], clock: float
    ) -> tuple[float, float]:
        """Where the creature's tile is on the screen, with its little idle bounce."""
        asleep = entity.monster is not None and entity.monster.pastime.kind == SLEEPING
        still = asleep or Ailments.is_still(entity)
        bob = 0.0 if still else math.sin(clock * 4 + entity.eid) * 1.2
        x = visual.px * TILE + offset[0] + visual.ox
        return x, visual.py * TILE + offset[1] + visual.oy + bob

    @classmethod
    def corner(
        cls,
        entity: Entity,
        visual: EntityVisual,
        image: pygame.Surface,
        offset: tuple[int, int],
        clock: float,
    ) -> tuple[float, float]:
        """The top left corner of a sprite; tall ones stand on their tile and reach above it."""
        x, y = cls._foot(entity, visual, offset, clock)
        return x - (image.get_width() - TILE) // 2, y - (image.get_height() - TILE)

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        visuals: VisualTracker,
        offset: tuple[int, int],
        clock: float,
    ) -> None:
        for eid, visual in visuals.by_depth():
            entity = world.entity(eid)
            is_hero = entity.is_player and not entity.is_echo
            if not is_hero and not world.spotted(entity):
                continue
            sprite, white = self.sprites_for(world, entity, visual.pose)
            px, py = self._foot(entity, visual, offset, clock)
            pygame.draw.ellipse(screen, (0, 0, 0), (px + 6, py + TILE - 7, TILE - 12, 6))
            corner = self.corner(entity, visual, sprite, offset, clock)
            wounded = Ailments.bleeding(entity)
            if wounded:
                WoundRenderer.pool(screen, corner, sprite.get_size())
            screen.blit(sprite, corner)
            self._coats.draw(screen, Ailments.coat(entity), sprite, white, corner, clock)
            if wounded:
                WoundRenderer.cuts(screen, white, corner, clock)
            if visual.flash > 0:
                screen.blit(self._flinch(white, visual), corner)

    @staticmethod
    def _flinch(white: pygame.Surface, visual: EntityVisual) -> pygame.Surface:
        """The creature's shape in the colour of the blow, fading as the pain passes."""
        shape = white.copy()
        strength = round(FLINCH_ALPHA * min(1.0, visual.flash / FLASH_TIME))
        shape.fill((*visual.hue, strength), special_flags=pygame.BLEND_RGBA_MULT)
        return shape

    def draw_bars(
        self,
        screen: pygame.Surface,
        world: World,
        visuals: VisualTracker,
        offset: tuple[int, int],
        clock: float,
    ) -> None:
        """Health bars come after the light, so they are easy to read in the dark."""
        for eid, visual in visuals.by_depth():
            entity = world.entity(eid)
            if entity.is_player and not entity.is_echo:
                continue
            if not world.spotted(entity):
                continue
            max_hp = self._stats.max_hp(entity)
            if entity.health.hp < max_hp and not BossRules.is_boss(entity):
                px = visual.px * TILE + offset[0] + visual.ox
                py = visual.py * TILE + offset[1] + visual.oy + math.sin(clock * 4 + eid) * 1.2
                pygame.draw.rect(screen, HEALTH_BACK, (px + 4, py - 4, TILE - 8, 4))
                pygame.draw.rect(
                    screen, RED, (px + 4, py - 4, (TILE - 8) * entity.health.hp / max_hp, 4)
                )

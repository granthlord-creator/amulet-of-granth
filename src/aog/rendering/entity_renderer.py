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

from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.rendering.constants import RED, TILE
from aog.rendering.lurk_hint_renderer import LurkHintRenderer
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.rendering.visual_tracker import VisualTracker
from aog.systems.stats_system import StatsSystem

HEALTH_BACK = (40, 0, 0)
ECHO_TINT = (90, 170, 230, 190)
ECHO_GLOW = (30, 85, 130, 0)


class EntityRenderer:
    def __init__(self, atlas: SpriteAtlas, stats: StatsSystem) -> None:
        self._atlas = atlas
        self._stats = stats

    def sprites_for(self, world: World, entity: Entity) -> tuple[pygame.Surface, pygame.Surface]:
        if entity.is_player:
            progression = entity.progression
            tunic = world.content.classes[progression.class_key].tunic
            skin = world.content.races[progression.race_key].skin
            sprites = self._atlas.player(dict(entity.equipment.slots), tunic, skin)
            return self._ghostly(sprites) if entity.is_echo else sprites
        return self._atlas.monster(entity.monster.kind)

    @staticmethod
    def _ghostly(
        sprites: tuple[pygame.Surface, pygame.Surface],
    ) -> tuple[pygame.Surface, pygame.Surface]:
        """The player's sprite as pale, see-through light."""
        ghost = sprites[0].convert_alpha()
        ghost.fill(ECHO_TINT, special_flags=pygame.BLEND_RGBA_MULT)
        ghost.fill(ECHO_GLOW, special_flags=pygame.BLEND_RGBA_ADD)
        return ghost, sprites[1]

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        visuals: VisualTracker,
        offset: tuple[int, int],
        clock: float,
    ) -> None:
        ox, oy = offset
        for eid, visual in visuals.by_depth():
            entity = world.entity(eid)
            is_hero = entity.is_player and not entity.is_echo
            if not is_hero and not world.visible[entity.position.x, entity.position.y]:
                continue
            if entity.awareness.lurking:
                color = world.content.monsters[entity.monster.kind].blood
                spot = (visual.px * TILE + ox, visual.py * TILE + oy)
                LurkHintRenderer.draw(screen, *spot, color, clock)
                continue
            sprite, white = self.sprites_for(world, entity)
            bob = math.sin(clock * 4 + eid) * 1.2
            px = visual.px * TILE + ox + visual.ox
            py = visual.py * TILE + oy + visual.oy + bob
            pygame.draw.ellipse(screen, (0, 0, 0), (px + 6, py + TILE - 7, TILE - 12, 6))
            image = white if visual.flash > 0 else sprite
            screen.blit(
                image, (px - (image.get_width() - TILE) // 2, py - (image.get_height() - TILE))
            )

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
            if entity.is_player and not entity.is_echo or entity.awareness.lurking:
                continue
            if not world.visible[entity.position.x, entity.position.y]:
                continue
            max_hp = self._stats.max_hp(entity)
            if entity.health.hp < max_hp:
                px = visual.px * TILE + offset[0] + visual.ox
                py = visual.py * TILE + offset[1] + visual.oy + math.sin(clock * 4 + eid) * 1.2
                pygame.draw.rect(screen, HEALTH_BACK, (px + 4, py - 4, TILE - 8, 4))
                pygame.draw.rect(
                    screen, RED, (px + 4, py - 4, (TILE - 8) * entity.health.hp / max_hp, 4)
                )

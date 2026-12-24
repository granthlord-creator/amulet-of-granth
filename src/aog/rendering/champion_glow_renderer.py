"""
Classes or Structs:
    ChampionGlowRenderer: Draws the bright blue outline around Champions.

Purpose:
    This module makes a Champion stand out from every other monster at a glance.
    The outline is drawn after the light, so it is just as clear in the dark or with light off.
    It never covers the monster itself, which keeps the sprite readable.

Description:
    ChampionGlowRenderer builds a sharp line and a soft halo from the outline of a sprite.
    Both are cached for each kind of monster and only their brightness changes with the pulse.
    EntityRenderer supplies the exact place, so the outline moves along with its monster.
"""

from __future__ import annotations

import math

import pygame

from aog.ecs.world import World
from aog.rendering.constants import CHAMPION_BLUE
from aog.rendering.entity_renderer import EntityRenderer
from aog.rendering.visual_tracker import VisualTracker

REACH = 6
LAYERS = ((6, 60), (4, 110), (2, 255))
PULSE = 2.4


class ChampionGlowRenderer:
    def __init__(self, entities: EntityRenderer) -> None:
        self._entities = entities
        self._cache: dict[str, pygame.Surface] = {}

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        visuals: VisualTracker,
        offset: tuple[int, int],
        clock: float,
    ) -> None:
        for monster in world.monsters():
            if monster.monster is None or monster.monster.champion is None:
                continue
            visual = visuals.get(monster.eid)
            if visual is None or not world.spotted(monster):
                continue
            sprite = self._entities.sprites_for(world, monster)[0]
            glow = self._outline(monster.monster.kind, sprite)
            glow.set_alpha(round(205 + 50 * math.sin(clock * PULSE)))
            x, y = self._entities.corner(monster, visual, sprite, offset, clock)
            screen.blit(glow, (x - REACH, y - REACH))

    def _outline(self, kind: str, sprite: pygame.Surface) -> pygame.Surface:
        if kind not in self._cache:
            shape = pygame.mask.from_surface(sprite)
            size = (sprite.get_width() + REACH * 2, sprite.get_height() + REACH * 2)
            out = pygame.Surface(size, pygame.SRCALPHA)
            for reach, alpha in LAYERS:
                ring = pygame.mask.Mask(size)
                for dx in range(-reach, reach + 1):
                    for dy in range(-reach, reach + 1):
                        if dx * dx + dy * dy <= reach * reach + 1:
                            ring.draw(shape, (REACH + dx, REACH + dy))
                ring.erase(shape, (REACH, REACH))
                color = (*CHAMPION_BLUE, alpha)
                ring.to_surface(out, setcolor=color, unsetcolor=None)
            self._cache[kind] = out
        return self._cache[kind]

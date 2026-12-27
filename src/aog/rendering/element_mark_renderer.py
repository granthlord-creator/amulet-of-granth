"""
Classes or Structs:
    ElementMarkRenderer: Shows the elemental mark that an enemy carries.

Purpose:
    This module lets the player see at a glance who is ready to react.
    The sign stands at the shoulder of the enemy, so it never covers the eye above its head.
    A mark that is about to fade blinks.

Description:
    The renderer reads the marks from the status buffs through ElementMarks.
    Only enemies the player can see are shown.
    The pictures come from ElementGlyphs.
"""

from __future__ import annotations

import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.element_glyphs import ElementGlyphs
from aog.rendering.visual_tracker import VisualTracker
from aog.systems.elements.constants import MARK_PREFIX
from aog.systems.elements.element_marks import ElementMarks

FADING_TURNS = 2
BLINKS_PER_SECOND = 3


class ElementMarkRenderer:
    @staticmethod
    def draw(
        screen: pygame.Surface,
        world: World,
        visuals: VisualTracker,
        offset: tuple[int, int],
        clock: float,
    ) -> None:
        for monster in world.monsters():
            element = ElementMarks.of(monster)
            visual = visuals.get(monster.eid)
            if not element or visual is None or not world.spotted(monster):
                continue
            fading = monster.status.buffs[MARK_PREFIX + element] <= FADING_TURNS
            if fading and int(clock * BLINKS_PER_SECOND * 2) % 2:
                continue
            image = ElementGlyphs.of(element)
            x = round(visual.px * TILE + offset[0] + TILE - image.get_width() + 4)
            y = round(visual.py * TILE + offset[1] - 4)
            screen.blit(image, (x, y))

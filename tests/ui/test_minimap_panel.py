"""
Classes or Structs:
    None

Purpose:
    This module tests which items the minimap gives away.
    Most heroes only see items on ground they have explored.
    Dwarves sense treasure, so they see every item on the floor.

Description:
    The panel is drawn onto a plain surface with nothing explored.
    Pixels in the item colour show whether an item was marked.
    The dwarf's trait is read through the real modifier system.
"""

from __future__ import annotations

import numpy as np
import pygame

from aog.content import modifier_keys as mk
from aog.rendering.font_book import FontBook
from aog.ui.constants import MINIMAP_PLATE
from aog.ui.minimap_panel import MinimapPanel
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import SAND


def marked_items(kit, race: str) -> bool:
    pygame.init()
    world = kit.world(4, "warrior", race)
    assert world.floor_items
    screen = pygame.Surface((1280, 720))
    senses = kit.rules.modifiers.of(world.player).has(mk.SENSE_TREASURE)
    unexplored = np.zeros(world.visible.shape, dtype=bool)
    MinimapPanel(UiTheme.build(FontBook())).draw(screen, world, unexplored, 0, senses)
    pixels = pygame.surfarray.array3d(screen.subsurface(MINIMAP_PLATE.inflate(-16, -16)))
    return bool((pixels == np.array(SAND)).all(axis=2).any())


def test_only_dwarves_sense_unexplored_items(kit):
    assert marked_items(kit, "dwarf")
    assert not marked_items(kit, "human")

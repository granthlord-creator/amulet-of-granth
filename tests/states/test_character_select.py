"""
Classes or Structs:
    None

Purpose:
    This module tests that the hero screen shows which list the keyboard is on.
    Players could not tell race, class and difficulty apart while using the arrow keys.
    Exactly one section may be lit at any time.

Description:
    The screen is drawn once for every section, without a window.
    The edge of each section's frame is compared with the same pixel of the other drawings.
    The frames must also stay clear of each other and of the screen's edge.
"""

from __future__ import annotations

from itertools import combinations

import pygame

from aog.states.playing.playing_state import PlayingState
from tests.states.playing.test_screen_modes import advance, machine  # noqa: F401


def test_only_the_active_section_is_framed(machine):  # noqa: F811
    select = advance(machine, PlayingState)._states.character_select(None)
    screen = pygame.Surface((1280, 720))
    areas = [select.section(column) for column in range(3)]
    assert all(screen.get_rect().contains(area) for area in areas)
    assert not any(a.colliderect(b) for a, b in combinations(areas, 2))
    lit = {}
    for active in range(3):
        select.column = active
        select.draw(screen)
        for column, area in enumerate(areas):
            lit[active, column] = tuple(screen.get_at((area.x, area.centery)))
    for column in range(3):
        assert lit[column, column] not in [lit[a, column] for a in range(3) if a != column]

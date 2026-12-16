"""
Classes or Structs:
    PerkListPanel: Lists the perks and mutations the character has gained.

Purpose:
    This module shows on the character screen how a run has shaped the hero.
    Perks are listed by name, with demonic mutations in red and combo perks in gold.
    Hovering is not needed, since the perk names are short and descriptive.

Description:
    PerkListPanel wraps perk names into lines that fit the bag column's width.
    It reads the ProgressionComponent and ContentRegistry and never changes game state.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.ecs.world import World
from aog.rendering.constants import GOLD, GREY, RED, WHITE
from aog.rendering.text_renderer import TextRenderer
from aog.systems.game_rules import GameRules
from aog.ui.inventory.constants import BAG_ORIGIN, PANEL

LINE = 22
SIZE = 20


class PerkListPanel:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text

    def draw(self, screen: pygame.Surface, world: World, rules: GameRules, top: int) -> None:
        progression = world.player.progression
        assert progression is not None
        x0, right = BAG_ORIGIN[0], PANEL.right - 20
        self._text.draw(screen, "Perks", (x0, top), GOLD, 22, shadow=False)
        if not progression.perks:
            self._text.draw(screen, "None yet (one every 3 levels)", (x0 + 70, top), GREY, SIZE)
            return
        x, y = x0 + 70, top
        for key in progression.perks:
            perk = rules.content.perks[key]
            color = RED if perk.mutation else (GOLD if perk.is_combo else WHITE)
            label = perk.name + "  "
            width = self._text.fonts.width(label, SIZE)
            if x + width > right:
                x, y = x0, y + LINE
            if y > PANEL.bottom - LINE:
                return
            self._text.draw(screen, label, (x, y), color, SIZE, shadow=False)
            x += width

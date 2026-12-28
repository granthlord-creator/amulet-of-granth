"""
Classes or Structs:
    InventoryGearPanel: Character figure with its gear slots and level progress.

Purpose:
    This module shows who the character is and what they wear.
    The figure wears exactly the gear in the slots around it.
    Experience and the reward of the next level stand below, so growth is no surprise.

Description:
    InventoryGearPanel draws the slots with the InventoryCellPainter and glows valid ones.
    The next attribute point is read from the class template's level cycle.
    Drag state comes from the InventoryController and is never changed here.
"""

from __future__ import annotations

import pygame

from aog.content.constants import SLOT_NAMES, SLOTS
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.systems.constants import BASE_CRIT_MULT
from aog.ui.character_summary_panel import CharacterSummaryPanel
from aog.ui.hud_state import HudState
from aog.ui.inventory.cell_ref import CellRef
from aog.ui.inventory.constants import FIG_CENTER, FIG_SIZE, SPARE_HANDS
from aog.ui.inventory.inventory_cell_painter import InventoryCellPainter
from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import (
    BODY,
    BRASS_LIGHT,
    FAINT,
    GAIN,
    MUTED,
    OUTLINE,
    SAND,
    SAND_DEEP,
    TIME,
)

LEFT, WIDTH = 44, 348
LEVEL_TOP = 424
NAME_SIZE = 34
LONG_NAME_SIZE = 26
PORTRAIT = pygame.Rect(130, 156, 184, 164)
SHORT_NAMES = {"hand1": "Main", "hand2": "Off", "amulet": "Neck", "gloves": "Hands"}
SHORT_NAMES |= {"spare1": "Main 2", "spare2": "Off 2"}


class InventoryGearPanel:
    def __init__(self, theme: UiTheme, atlas: SpriteAtlas, cells: InventoryCellPainter) -> None:
        self._theme = theme
        self._atlas = atlas
        self._cells = cells

    def draw(
        self,
        screen: pygame.Surface,
        hud: HudState,
        controller: InventoryController,
        mouse: tuple[int, int],
    ) -> None:
        player = hud.world.player
        progress, content = player.progression, hud.rules.content
        template = content.classes[progress.class_key]
        self._draw_name(screen, hud)
        shadow = pygame.Rect(0, 0, 112, 16)
        shadow.center = (FIG_CENTER[0], FIG_CENTER[1] + FIG_SIZE // 2 - 6)
        pygame.draw.rect(screen, OUTLINE, shadow)
        skin = content.races[progress.race_key].skin
        figure = self._atlas.figure(dict(player.equipment.slots), template.tunic, FIG_SIZE, skin)
        screen.blit(figure, figure.get_rect(center=FIG_CENTER))
        self._draw_slots(screen, hud, controller, mouse)
        self._draw_level(screen, hud)

    def _draw_name(self, screen: pygame.Surface, hud: HudState) -> None:
        """Name and title over race and class; a long title moves to a line of its own."""
        theme, content, x = self._theme, hud.rules.content, FIG_CENTER[0]
        heading, kind = hud.hero.full_name(content), hud.hero.kind(content)
        if theme.text.fonts.width(heading, NAME_SIZE) <= WIDTH:
            theme.headings.draw(screen, heading, x, 32, NAME_SIZE)
            theme.text.draw(screen, kind, (x, 62), MUTED, center=True)
            return
        theme.headings.draw(screen, hud.hero_name, x, 27, LONG_NAME_SIZE)
        theme.text.draw(screen, f"the {hud.hero.title(content)}", (x, 46), BRASS_LIGHT, center=True)
        theme.text.draw(screen, kind, (x, 65), MUTED, center=True)

    def _draw_slots(
        self,
        screen: pygame.Surface,
        hud: HudState,
        controller: InventoryController,
        mouse: tuple[int, int],
    ) -> None:
        world, rules = hud.world, hud.rules
        drag_key = controller.item_at(controller.press) if controller.dragging else None
        spare = tuple(SPARE_HANDS) if rules.sets.allowed(world.player) else ()
        for slot in (*SLOTS, *spare):
            rect = controller.layout.slot_rect(slot)
            key = controller.item_at(CellRef.worn(slot))
            hand = SPARE_HANDS.get(slot, slot)
            fits = drag_key is not None and hand in rules.content.item(drag_key).slots
            choice = TIME if controller.is_choice(CellRef.worn(slot)) else None
            hidden = controller.dragging and controller.press == CellRef.worn(slot)
            hover = bool(rect.collidepoint(mouse))
            self._cells.paint(
                screen, world, rules, rect, key, hidden, GAIN if fits else choice, hover
            )
            if not key:
                label = SHORT_NAMES.get(slot) or SLOT_NAMES[slot]
                self._theme.text.draw(
                    screen, label, (rect.centerx, rect.centery - 7), FAINT, center=True
                )

    def _draw_level(self, screen: pygame.Surface, hud: HudState) -> None:
        text, progress = self._theme.text, hud.world.player.progression
        rules = hud.rules.content.progression
        self._theme.frames.divider(screen, LEFT, LEVEL_TOP - 14, WIDTH)
        fraction, label = CharacterSummaryPanel.experience(hud)
        text.draw(screen, f"Level {progress.level}", (LEFT, LEVEL_TOP + 6), BRASS_LIGHT)
        text.draw(screen, label, (LEFT + WIDTH, LEVEL_TOP + 6), MUTED, right=True)
        tube = pygame.Rect(LEFT + 4, LEVEL_TOP + 34, WIDTH - 8, 10)
        self._theme.frames.bar(screen, tube, fraction, SAND, SAND_DEEP)
        y = LEVEL_TOP + 62
        if progress.level < rules.max_level:
            reward = f"+1 to a stat, +{rules.hp_per_level} Health"
            text.draw(screen, "Next level", (LEFT, y), BODY)
            text.draw(screen, reward, (LEFT + WIDTH, y), TIME, right=True)
        self._draw_powers(screen, hud, y + 34)

    def _draw_powers(self, screen: pygame.Surface, hud: HudState, y: int) -> None:
        """Special powers that have no number in the table."""
        derived, text = hud.rules.stats.derive(hud.world.player), self._theme.text
        rows = [hud.rules.content.elements[key] for key in dict.fromkeys(derived.procs)]
        powers = [(f"{spec.name}: {spec.description}", spec.color) for spec in rows]
        if derived.damage_pct:
            powers.append((f"All your damage {derived.damage_pct:+d}%", BODY))
        if derived.crit_mult != BASE_CRIT_MULT:
            powers.append((f"Crits deal {derived.crit_mult}% damage", SAND))
        if derived.block:
            powers.append((f"Block: {derived.block}% of hits, with a shield", TIME))
        if derived.lifesteal:
            powers.append((f"Lifesteal: heals {derived.lifesteal}% of your damage", GAIN))
        if derived.thorns:
            powers.append((f"Thorns: {derived.thorns} damage to attackers", GAIN))
        powers.append((f"Heals 1 every {derived.regen_every} turns, up to half health", MUTED))
        text.draw(screen, "Powers", (LEFT, y), BRASS_LIGHT)
        y += 26
        for sentence, color in powers:
            for line in text.wrap(sentence, WIDTH):
                if y > 670:
                    return
                text.draw(screen, line, (LEFT, y), color)
                y += 22

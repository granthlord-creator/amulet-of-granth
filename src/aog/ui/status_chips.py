"""
Classes or Structs:
    StatusChip: Frozen dataclass for one effect on the player.
    StatusChips: Stack of small plates that lists the effects on the player.

Purpose:
    This module shows poison, bleeding and magic effects with the turns they have left.
    They used to share one line that ran underneath the hotbar.
    A stack grows upwards instead, so any number of effects stays readable.

Description:
    The chips method turns the status component into StatusChip values without drawing.
    The draw method stacks one plate per chip above the vitals plate.
    Harmful effects are red or green and helpful ones are blue, each with its own icon.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from aog.core.types import Color
from aog.systems.constants import BUFFS
from aog.ui.constants import VITALS_PLATE
from aog.ui.hud_state import HudState
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import LOSS, MUTED, TIME
from aog.ui.theme.icon_painter import ICON_PIXELS

POISON = (132, 220, 84)
DOTS = {
    "burn": ("flame", "Burning", (255, 140, 60)),
    "poison_dot": ("skull", "Poisoned", POISON),
    "venom": ("skull", "Envenomed", POISON),
    "rot": ("skull", "Rotting", POISON),
    "blood": ("drop", "Bleeding", LOSS),
}
UNKNOWN_DOT = ("drop", "Hurting", LOSS)
BUFF_ICONS = {
    "haste": "bolt",
    "sloth": "down",
    "might": "sword",
    "stoneskin": "shield",
    "brace": "shield",
    "holy_guard": "shield",
    "rage": "flame",
    "elven_grace": "boot",
    "iron_will": "shield",
    "bloodlust": "drop",
    "hidden": "cloak",
    "ambush": "cloak",
    "mist": "wind",
    "statue": "mountain",
    "poisoned_blade": "sword",
    "stone_ward": "mountain",
    "earthen_might": "mountain",
    "mountain_heart": "mountain",
    "granite_form": "mountain",
    "blood_pact": "drop",
    "bloodstone": "drop",
    "thornrot": "skull",
    "magma_shell": "flame",
    "thunder_ward": "bolt",
    "glacier_shell": "snow",
}
HARMFUL = frozenset({"sloth"})
CHIP_HEIGHT = 30


@dataclass(frozen=True, slots=True)
class StatusChip:
    icon: str
    label: str
    turns: int
    color: Color


class StatusChips:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    @staticmethod
    def chips(hud: HudState) -> list[StatusChip]:
        player = hud.world.player
        status = player.status
        chips: list[StatusChip] = []
        if status.poison_turns:
            label = f"Poisoned: -{status.poison} HP a turn"
            chips.append(StatusChip("drop", label, status.poison_turns, POISON))
        if status.ward:
            label = f"Shield: absorbs {status.ward}"
            chips.append(StatusChip("shield", label, status.ward_turns, TIME))
        if status.bleed_turns:
            label = f"Bleeding: -{hud.rules.stats.bleed_damage(player)} HP a turn"
            chips.append(StatusChip("drop", label, status.bleed_turns, LOSS))
        for kind, (power, turns) in sorted(status.dots.items()):
            icon, name, color = DOTS.get(kind, UNKNOWN_DOT)
            chips.append(StatusChip(icon, f"{name}: -{power} HP a turn", turns, color))
        for buff, turns in sorted(status.buffs.items()):
            color = LOSS if buff in HARMFUL else TIME
            icon = BUFF_ICONS.get(buff, "spark")
            chips.append(StatusChip(icon, BUFFS[buff].display_name, turns, color))
        return chips

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        text, y = self._theme.text, VITALS_PLATE.y - 6
        for chip in self.chips(hud):
            y -= CHIP_HEIGHT + 2
            turns = f"{chip.turns}t"
            width = text.fonts.width(chip.label, 22) + text.fonts.width(turns, 22)
            plate = pygame.Rect(VITALS_PLATE.x, y, (width + ICON_PIXELS + 36) // 2 * 2, CHIP_HEIGHT)
            self._theme.frames.plate(screen, plate)
            self._theme.icons.draw(screen, chip.icon, chip.color, (plate.x + 8, y + 4))
            text.draw(screen, chip.label, (plate.x + ICON_PIXELS + 14, y + 8), chip.color)
            text.draw(screen, turns, (plate.right - 10, y + 8), MUTED, right=True)

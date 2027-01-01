"""
Classes or Structs:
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

import pygame

from aog.systems.constants import BUFFS, WAITING_BUFFS
from aog.systems.crafts.constants import MUTAGEN
from aog.ui.constants import VITALS_PLATE
from aog.ui.craft_chips import CraftChips
from aog.ui.habit_chips import OWN_CHIPS, HabitChips
from aog.ui.hud_state import HudState
from aog.ui.keywords.buff_text import BuffText
from aog.ui.keywords.constants import KEYWORDS
from aog.ui.status_chip import StatusChip
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS_LIGHT, LOSS, MUTED, TIME
from aog.ui.theme.icon_painter import ICON_PIXELS
from aog.ui.tooltip import Line

POISON = (132, 220, 84)
DOTS = {
    "burn": ("flame", "Burn", (255, 140, 60)),
    "poison_dot": ("skull", "Poison", POISON),
    "venom": ("skull", "Venom", POISON),
    "rot": ("skull", "Rot", POISON),
    "blood": ("drop", "Bleed", LOSS),
}
UNKNOWN_DOT = ("drop", "Hurting", LOSS)
BUFF_ICONS = {
    "haste": "bolt",
    "sloth": "down",
    "rooted": "down",
    "might": "sword",
    "arcane": "star",
    "stoneskin": "shield",
    "brace": "shield",
    "duel": "sword",
    "brace_firm": "shield",
    "rampage": "flame",
    "shrug_off": "shield",
    "shield_of_faith": "star",
    "free_move": "boot",
    "crane_step": "boot",
    "mutagen": "sword",
    "share_wounds": "drop",
    "light_feet": "boot",
    "skirmish": "boot",
    "skirmish_rest": "clock",
    "opening_blow": "sword",
    "flowing_water": "wind",
    "keen_moment": "star",
    "stone_stance": "mountain",
    "vengeful": "sword",
    "slippery": "boot",
    "dug_in": "shield",
    "springing": "boot",
    "steady_aim": "bow",
    "hidden": "cloak",
    "ambush": "cloak",
    "erased_wounds": "drop",
    "poisoned_blade": "sword",
    "absorb": "star",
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
    "weakened": "down",
    "riposte": "sword",
    "quick_feet": "boot",
    "fist_step": "boot",
    "vaulting": "boot",
    "ringing": "sword",
    "focus": "star",
    "studious": "star",
    "nervous": "boot",
    "impatient": "down",
    "tipsy": "flask",
    "temper": "shield",
    "supper": "flask",
    "lent": "clock",
    "owed": "clock",
    "sulking": "down",
    "belled": "down",
    "overfed": "down",
    "dimmed": "down",
    "mixed_up": "down",
    "unhealed": "down",
    "apron": "flask",
    "ovation": "star",
    "dawn": "star",
    "first_spell": "star",
}
HARMFUL = frozenset(
    {
        *("sloth", "rooted", "weakened", "impatient", "owed"),
        *("sulking", "belled", "overfed", "dimmed", "mixed_up", "unhealed"),
    }
)
CHIP_HEIGHT = 30
ABOUT_POISON = KEYWORDS["Poison"][1]
ABOUT_BLEED = KEYWORDS["Bleed"][1]
ABOUT_SHIELD = "Takes damage in your place."
ABOUT_DOT = "Hurts every turn."


class StatusChips:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self._shown: list[tuple[pygame.Rect, StatusChip]] = []

    @staticmethod
    def chips(hud: HudState) -> list[StatusChip]:
        player = hud.world.player
        status, mods = player.status, hud.rules.modifiers.of(player)
        chips: list[StatusChip] = []
        if status.poison_turns:
            label = f"Poison: -{status.poison} HP a turn"
            chips.append(StatusChip("drop", label, status.poison_turns, POISON, ABOUT_POISON))
        if status.ward:
            label = f"Shield: absorbs {status.ward}"
            chips.append(StatusChip("shield", label, status.ward_turns, TIME, ABOUT_SHIELD))
        if status.bleed_turns:
            label = f"Bleed: -{hud.rules.stats.bleed_damage(player)} HP a turn"
            chips.append(StatusChip("drop", label, status.bleed_turns, LOSS, ABOUT_BLEED))
        for kind, (power, turns, *_) in sorted(status.dots.items()):
            icon, name, color = DOTS.get(kind, UNKNOWN_DOT)
            chips.append(StatusChip(icon, f"{name}: -{power} HP a turn", turns, color, ABOUT_DOT))
        for buff, turns in sorted(status.buffs.items()):
            if buff == MUTAGEN or buff in OWN_CHIPS:
                continue  # Shown with its bonus by the chips below.
            color = LOSS if buff in HARMFUL else TIME
            icon = BUFF_ICONS.get(buff, "spark")
            name, about = BUFFS[buff].display_name, BuffText.of(buff, mods)
            left = 0 if buff in WAITING_BUFFS else turns
            chips.append(StatusChip(icon, name, left, color, about))
        return chips + HabitChips.of(hud) + CraftChips.of(hud)

    def hint_at(self, pos: tuple[int, int]) -> tuple[list[Line], pygame.Rect] | None:
        """The explanation of the effect under the mouse, and where its label is."""
        for rect, chip in self._shown:
            if rect.collidepoint(pos):
                plural = "s" if chip.turns != 1 else ""
                left = f"{chip.turns} turn{plural} left" if chip.turns else ""
                lines = [(chip.label, BRASS_LIGHT), (chip.about, BODY), (left, MUTED)]
                return [line for line in lines if line[0]], rect
        return None

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        text, y = self._theme.text, VITALS_PLATE.y - 6
        self._shown = []
        for chip in self.chips(hud):
            y -= CHIP_HEIGHT + 2
            turns = f"{chip.turns}t" if chip.turns else ""
            width = text.fonts.width(chip.label, 22) + text.fonts.width(turns, 22)
            plate = pygame.Rect(VITALS_PLATE.x, y, (width + ICON_PIXELS + 36) // 2 * 2, CHIP_HEIGHT)
            self._shown.append((plate, chip))
            self._theme.frames.plate(screen, plate)
            self._theme.icons.draw(screen, chip.icon, chip.color, (plate.x + 8, y + 4))
            text.draw(screen, chip.label, (plate.x + ICON_PIXELS + 14, y + 8), chip.color)
            text.draw(screen, turns, (plate.right - 10, y + 8), MUTED, right=True)

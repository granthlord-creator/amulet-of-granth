"""
Classes or Structs:
    TalentPickOverlay: Modal cards for picking one of the options of a class path step.

Purpose:
    This module shows what a hero can learn at levels such as 5, 10, 15 and 20.
    Both options are on screen together, with their picture, their numbers and what they improve.
    The game waits behind it, so nobody fights on with an open pick.

Description:
    TalentPickOverlay extends BaseCardOverlay and reads the open step from the world.
    A new ability shows its recharge, and an upgrade names the abilities it improves.
    The pictures come from the same book as those on the hotbar.
"""

from __future__ import annotations

import pygame

from aog.content.talent_template import TalentTemplate
from aog.ui.base_card_overlay import PADDING, BaseCardOverlay
from aog.ui.facts.skill_lines import SkillLines
from aog.ui.hud_state import HudState
from aog.ui.theme.constants import BODY, BRASS_LIGHT, MUTED

ICON_SCALE = 6
ICON_Y, NAME_Y, KIND_Y, TEXT_Y, LINE = 58, 108, 134, 176, 24
FACTS_GAP = 10


class TalentPickOverlay(BaseCardOverlay):
    card_width = 360
    card_height = 430
    divider_y = 160

    def title(self, hud: HudState) -> str:
        step = hud.world.open_step
        if step is None:
            return ""
        if step.title:
            return step.title
        if step.echo:
            return f"Level {step.level}: choose an upgrade for your Echo"
        what = "a new ability" if step.teaches_ability else "an upgrade"
        return f"Level {step.level}: choose {what}"

    def count(self, hud: HudState) -> int:
        step = hud.world.open_step
        return len(step.options) if step is not None else 0

    def card(
        self, screen: pygame.Surface, rect: pygame.Rect, hud: HudState, index: int, chosen: bool
    ) -> None:
        step = hud.world.open_step
        assert step is not None
        text, talent = self._theme.text, step.options[index]
        icon = self._theme.powers.icon(talent.key, ICON_SCALE)
        screen.blit(icon, icon.get_rect(center=(rect.centerx, rect.y + ICON_Y)))
        name_color = BRASS_LIGHT if chosen else BODY
        text.draw(screen, talent.name, (rect.centerx, rect.y + NAME_Y), name_color, center=True)
        ability = hud.rules.abilities.get(talent.key)
        kind = "Improves your Echo" if step.echo else self.kind(hud, talent)
        text.draw(screen, kind, (rect.centerx, rect.y + KIND_Y), MUTED, center=True)
        for i, line in enumerate(text.wrap(talent.desc, rect.w - PADDING * 2)):
            place = (rect.centerx, rect.y + TEXT_Y + i * LINE)
            text.draw(screen, line, place, BODY, center=True)
        if ability is None:
            return
        y = rect.y + TEXT_Y + (i + 1) * LINE + FACTS_GAP
        for sentence, color in SkillLines.ability(hud.world, hud.rules, ability):
            for line in text.wrap(sentence, rect.w - PADDING * 2):
                text.draw(screen, line, (rect.centerx, y), color, center=True)
                y += LINE

    @staticmethod
    def kind(hud: HudState, talent: TalentTemplate) -> str:
        """Whether this is a new ability, or which abilities an upgrade improves."""
        abilities = hud.rules.abilities
        if abilities.get(talent.key) is not None:
            return "New ability"
        if not talent.mods:
            return "As the second element:"
        if not talent.upgrades:
            return "Always active"
        names = [abilities.get(key).display_name for key in talent.upgrades]
        return f"Improves {' and '.join(names)}"

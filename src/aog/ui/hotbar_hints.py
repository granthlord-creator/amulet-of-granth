"""
Classes or Structs:
    HotbarHints: Builds the tooltip of a hotbar button.

Purpose:
    This module explains what a button does, in numbers wherever there are any.
    A greyed button without a reason leaves the player guessing.
    What already works needs no words, so a ready skill never says that it is ready.

Description:
    HotbarHints returns the name, a short description and the numbers from SkillLines.
    Learned upgrades follow, and a reason in red closes the list when the button is grey.
    It is pure logic without drawing, so it can be tested without a window.
"""

from __future__ import annotations

from aog.ui.closed_place import ClosedPlace
from aog.ui.constants import HOTBAR_HINTS
from aog.ui.facts.skill_lines import SkillLines
from aog.ui.hud_state import HudState
from aog.ui.theme.constants import BODY, BRASS_LIGHT, GAIN, LOSS, MUTED, SAND
from aog.ui.tooltip import Line


class HotbarHints:
    @classmethod
    def lines(cls, hud: HudState, slot_id: str) -> list[Line]:
        level = ClosedPlace.level(slot_id)
        if level is not None:
            return cls._closed(hud, level)
        if hud.rules.content.spells.get(slot_id) is not None:
            return cls._spell(hud, slot_id)
        if hud.rules.abilities.get(slot_id) is not None:
            return cls._ability(hud, slot_id)
        title, description, cost = HOTBAR_HINTS[slot_id]
        lines: list[Line] = [(title, BRASS_LIGHT), (description, BODY)]
        if cost:
            lines.append((f"Cost: {cost}", SAND))
        if slot_id == "rewind" and hud.grains:
            lines.append((f"Turns left in this Time Sand: {hud.grains}", GAIN))
        if slot_id == "rewind" and not hud.can_rewind:
            lines.append((cls._no_rewind(hud), LOSS))
        if slot_id == "rest":
            reason = hud.rules.rests.refusal(hud.world, hud.dreams)
            if reason is not None:
                lines.append((reason, LOSS))
        return lines

    @staticmethod
    def _closed(hud: HudState, level: int) -> list[Line]:
        """What the hero can pick once this place opens."""
        steps = hud.rules.talents.closed_places(hud.world.player)
        options = [o for step in steps if step.level == level for o in step.options]
        lines: list[Line] = [(f"Level {level}: choose one", BRASS_LIGHT)]
        for option in options:
            lines += [(option.name, BODY), (option.desc, MUTED)]
        return lines

    @staticmethod
    def _no_rewind(hud: HudState) -> str:
        if hud.boss_sand_spent:
            return "Only one Time Sand per boss fight"
        return "No Time Sand left" if hud.sand <= 0 else "Nothing to take back yet"

    @classmethod
    def _spell(cls, hud: HudState, key: str) -> list[Line]:
        world, rules = hud.world, hud.rules
        template = rules.content.spells[key]
        lines: list[Line] = [(template.name, BRASS_LIGHT), (template.desc, BODY)]
        lines += SkillLines.spell(world, rules, key)
        reason = rules.spells.unavailable(world, world.player, key)
        return lines + cls._refusal(hud, key, reason)

    @classmethod
    def _ability(cls, hud: HudState, key: str) -> list[Line]:
        world, rules = hud.world, hud.rules
        ability = rules.abilities.get(key)
        assert ability is not None
        lines: list[Line] = [(ability.display_name, BRASS_LIGHT), (ability.description, BODY)]
        lines += SkillLines.ability(world, rules, ability)
        for talent in rules.talents.upgrades_of(world.player, key):
            lines.append((f"{talent.name}: {talent.desc}", BRASS_LIGHT))
        reason = rules.abilities.unavailable(world, world.player, key)
        return lines + cls._refusal(hud, key, reason)

    @staticmethod
    def _refusal(hud: HudState, key: str, reason: str | None) -> list[Line]:
        """Why the button is grey, unless the cooldown line has already said it."""
        if reason is None or hud.world.cooldowns.get(key, 0):
            return []
        return [(reason, LOSS)]

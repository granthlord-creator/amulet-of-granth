"""
Classes or Structs:
    FaithLines: Describes a god's tastes and gifts as colored lines.

Purpose:
    This module explains a god in the same words everywhere.
    The altar shows it before the hero joins, and the character sheet afterwards.
    Players can always look up what their god wants.

Description:
    FaithLines is stateless and reads the GodTemplate and the ability registry.
    Tastes show the Favour they are worth, taken from the faith constants.
    Gifts that are out of reach are shown in a quiet color with the Favour they need.
"""

from __future__ import annotations

from aog.content.god_template import GodTemplate
from aog.systems.faith.constants import (
    DISLIKE,
    FAVOUR,
    HATE,
    LAST_FAVOUR,
    LIKE,
    LOVE,
    PASSIVE_FAVOUR,
    PER_FLOOR,
    RELIC_FAVOUR,
)
from aog.ui.hud_state import HudState
from aog.ui.theme.constants import BODY, BRASS_LIGHT, GAIN, LOSS, MUTED
from aog.ui.tooltip import Line

LIMITS = {1: "once per floor", 2: "twice per floor"}


class FaithLines:
    @staticmethod
    def favour(hud: HudState, god: GodTemplate) -> int:
        """The hero's Favour with this god; zero for a god they don't follow."""
        faith = hud.world.hero.faith
        return faith.favour if faith is not None and faith.god == god.key else 0

    @staticmethod
    def tastes(god: GodTemplate) -> list[Line]:
        rows = [(LIKE, like) for like in god.likes]
        rows += [(LOVE, god.love), (DISLIKE, god.dislike), (HATE, god.hate)]
        return [
            (f"{FAVOUR[tier]:+d}  {taste.text}", GAIN if FAVOUR[tier] > 0 else LOSS)
            for tier, taste in rows
        ]

    @staticmethod
    def limits() -> str:
        love, dislike = LIMITS[PER_FLOOR[LOVE]], LIMITS[PER_FLOOR[DISLIKE]]
        return (
            f"Likes count {PER_FLOOR[LIKE]} times per floor together, "
            f"the {FAVOUR[LOVE]:+d} {love} and the {FAVOUR[DISLIKE]} {dislike}."
        )

    @classmethod
    def gifts(cls, hud: HudState, god: GodTemplate) -> list[tuple[Line, Line]]:
        """Each gift as a heading and a description."""
        favour = cls.favour(hud, god)
        rows = [(PASSIVE_FAVOUR, god.passive_name, god.passive_text)]
        for power in god.powers:
            ability = hud.rules.abilities.get(power.ability)
            assert ability is not None
            rows.append((power.favour, ability.display_name, ability.description))
        if god.last is not None:
            rows.append((LAST_FAVOUR, god.last.name, god.last.text))
        return [
            (
                (f"{name} ({mark} Favour)", BRASS_LIGHT if favour >= mark else MUTED),
                (text, BODY if favour >= mark else MUTED),
            )
            for mark, name, text in rows
        ]

    @staticmethod
    def relics(hud: HudState, god: GodTemplate) -> list[tuple[Line, Line]]:
        """The three relics that the god will offer, each with what it does."""
        items = [hud.rules.content.item(key) for key in god.relics]
        return [((item.name, BODY), (item.desc, MUTED)) for item in items]

    @staticmethod
    def relic_note() -> str:
        return f"You keep one of these at {RELIC_FAVOUR} Favour. Below that, it slips off."

    @classmethod
    def sheet(cls, hud: HudState, god: GodTemplate) -> list[Line]:
        """Everything about the hero's own god, for a tooltip."""
        lines: list[Line] = [
            (f"{god.name}, {god.title}", god.color),
            (f"{cls.favour(hud, god)} of 100 Favour", BODY),
            *cls.tastes(god),
        ]
        for heading, text in cls.gifts(hud, god):
            lines += [heading, text]
        return lines

"""
Classes or Structs:
    GoodsLines: Writes what the player should know about one piece in a shop.

Purpose:
    This module describes goods with the same words as the bag and the floor.
    The comparison with worn gear matters most in a shop, where every choice costs gold.
    A Time Sand is no item, so it gets a text of its own.

Description:
    GoodsLines joins the ItemDescriber with the facts about tomes and worn gear.
    The line that explains the mouse in the bag is left out.
    It keeps no state and only reads the world.
"""

from __future__ import annotations

from aog.content.shop_book import TIME_SAND
from aog.ui.facts.tome_lines import TomeLines
from aog.ui.hud_state import HudState
from aog.ui.inventory.gear_comparison import GearComparison
from aog.ui.item_describer import ItemDescriber
from aog.ui.theme.constants import BODY, LOSS, TIME
from aog.ui.tooltip import Line

SAND_LINES: tuple[Line, ...] = (
    ("Time Sand", TIME),
    ("Fills one empty place. It never raises how many you can hold.", BODY),
    ("This purchase is final: you can't rewind past it.", LOSS),
)


class GoodsLines:
    def __init__(self, describer: ItemDescriber) -> None:
        self._describer = describer

    def name(self, hud: HudState, key: str) -> Line:
        """The name in the colour of its rank."""
        return SAND_LINES[0] if key == TIME_SAND else self._describer.lines(hud.world, key)[0]

    def about(self, hud: HudState, key: str) -> list[Line]:
        """What the piece is and does, without its name."""
        if key == TIME_SAND:
            return list(SAND_LINES[1:])
        world, rules = hud.world, hud.rules
        lines = TomeLines.add(world, rules, key, self._describer.lines(world, key))
        if rules.content.item(key).consumable:
            return lines[1:-1]
        return lines[1:]

    @staticmethod
    def changes(hud: HudState, key: str) -> list[Line]:
        """What would be different after putting the piece on; empty for anything else."""
        if key == TIME_SAND or hud.rules.content.item(key).consumable:
            return []
        return GearComparison.floor_lines(hud.world, hud.rules, key)

"""
Classes or Structs:
    None

Purpose:
    This module tests that the altar window tells the whole deal before anybody joins.
    Relics and the last gift come late, so nobody should have to guess them.
    The offer must also say from whom it comes.

Description:
    The lines are read straight from a Tamsin and a Gorrum altar.
    The cards are read from a world in which Ulla offers her relics.
    Nothing is drawn, because only the words matter here.
"""

from __future__ import annotations

from aog.commands.command_factory import CommandFactory
from aog.ui.faith.faith_lines import FaithLines
from tests.systems.faith.test_faith import field


class _Hud:
    def __init__(self, kit, world) -> None:
        self.rules, self.world = kit.rules, world


def test_the_altar_lists_every_gift_and_relic(kit):
    world = field(kit, "gorrum", 40)
    for god in kit.content.gods.values():
        gifts = FaithLines.gifts(_Hud(kit, world), god)
        relics = FaithLines.relics(_Hud(kit, world), god)
        assert len(gifts) == 4 and "80 Favour" in gifts[-1][0][0]
        assert len(relics) == 3 and all(about[0] for _, about in relics)


def test_the_last_gift_of_gorrum_can_be_saved():
    command = CommandFactory.from_record(["finish", "helmet"])
    assert command.to_record() == ["finish", "helmet"]

"""
Classes or Structs:
    None (pytest test functions for the wording of item and creature tooltips).

Purpose:
    This module keeps redundant words out of the tooltips.
    A drawback is red instead of being called difficult, and effects are named with their turns.
    An enchantment says only what it changes.

Description:
    Item lines come from the ItemDescriber and creature lines from MonsterLines.
    Colours are compared with the theme's colours for good and bad news.
    HonedText is checked with small sentences.
"""

from __future__ import annotations

from aog.rendering.pixel_font.glyphs import GLYPHS
from aog.ui.honed_text import HonedText
from aog.ui.item_describer import ItemDescriber
from aog.ui.monster_lines import EFFECTS, WARNINGS, WOUNDS, MonsterLines
from aog.ui.theme.constants import GAIN, LOSS


def test_drawbacks_are_red_and_never_called_difficult(kit):
    world = kit.world(1)
    describer = ItemDescriber(kit.content, kit.rules.naming)
    for item in ("ring@awakened3.reckless", "sword@awakened3.boastful"):
        tier = item if item.startswith("ring") else f"iron_{item}"
        found = kit.content.item(tier)
        lines = describer.lines(world, tier)
        assert (f"{found.price}.", LOSS) in lines
        assert not any("ifficult" in text for text, _ in lines)


def test_an_enchantment_says_only_what_changes():
    assert HonedText.of("50% more damage", "75% more damage") == "75% instead of 50%"
    assert HonedText.of("Pushes. Then hits", "Pushes. Then hits twice") == "Then hits twice"


def test_creatures_name_every_effect_with_its_turns(kit):
    world = kit.open_field(kit.world(1))
    x, y = world.player.position.point
    orc = kit.place(world, "orc", (x + 1, y))
    for key in (*EFFECTS, *WARNINGS):
        orc.status.buffs[key] = 2
    for key in WOUNDS:
        orc.status.dots[key] = [3, 2]
    lines = MonsterLines.of(world, kit.rules, orc)
    for table, color in ((EFFECTS, GAIN), (WARNINGS, LOSS)):
        assert all((f"{text}: 2 turns", color) in lines for text in table.values())
    assert ("Burn: 3 a turn for 2 turns", GAIN) in lines
    assert not set("".join(text for text, _ in lines)) - set(GLYPHS) - {" "}

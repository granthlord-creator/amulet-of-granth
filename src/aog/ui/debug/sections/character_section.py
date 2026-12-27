"""
Classes or Structs:
    CharacterSection: Debug panel section for setting the player's level and attributes.

Purpose:
    This module lets the tester see how gear and spells scale with growth.
    Level and the five attributes are chosen on sliders and applied with one button each.
    Applying only on a button press keeps the timeline free of one record per slider step.

Description:
    CharacterSection is a stateless panel part drawn with immediate-mode widgets each frame.
    Slider values are kept in the ImguiContext until applied and start at the player's values.
    Apply sends DebugSetLevelCommand or one DebugSetStatCommand per changed attribute.
"""

from __future__ import annotations

from aog.commands.debug.debug_set_level_command import DebugSetLevelCommand
from aog.commands.debug.debug_set_stat_command import MAX_STAT, MIN_STAT, DebugSetStatCommand
from aog.content.constants import STAT_NAMES, STATS
from aog.ui.debug.debug_host_protocol import DebugHostProtocol
from aog.ui.debug.imgui import ImguiContext, button, collapsing_header, label, slider_int

STAT_SLIDER_MAX = 40


class CharacterSection:
    def draw(self, ctx: ImguiContext, host: DebugHostProtocol) -> None:
        if not collapsing_header(ctx, "Character"):
            return
        progression = host.world.player.progression
        if progression is None:
            return
        max_level = host.rules.content.progression.max_level
        label(ctx, f"Level {progression.level}  xp {progression.xp}")
        ctx.layout.begin_row(2)
        start = int(ctx.get("char.level", progression.level))
        level = slider_int(ctx, "Level", start, 1, max_level)
        ctx.put("char.level", level)
        if button(ctx, "Set level", enabled=level != progression.level):
            host.act(DebugSetLevelCommand(level))
        wanted: dict[str, int] = {}
        for stat in STATS:
            current = progression.stats.get(stat, 0)
            high = min(max(STAT_SLIDER_MAX, current), MAX_STAT)
            start = int(ctx.get(f"char.{stat}", current))
            value = slider_int(ctx, STAT_NAMES[stat], start, MIN_STAT, high)
            ctx.put(f"char.{stat}", value)
            wanted[stat] = value
        changed = {s: v for s, v in wanted.items() if v != progression.stats.get(s, 0)}
        ctx.layout.begin_row(2)
        if button(ctx, f"Apply stats ({len(changed)} changed)", enabled=bool(changed)):
            for stat, value in changed.items():
                host.act(DebugSetStatCommand(stat, value))
        if button(ctx, "Reset sliders"):
            for stat in STATS:
                ctx.put(f"char.{stat}", progression.stats.get(stat, 0))
            ctx.put("char.level", progression.level)

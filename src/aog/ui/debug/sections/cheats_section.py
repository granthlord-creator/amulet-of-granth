"""
Classes or Structs:
    CheatsSection: Debug panel section with god mode, frozen AI and restore buttons.

Purpose:
    This module holds the quick switches a tester flips all the time.
    God mode and frozen monsters make controlled experiments possible.
    Heal, mana, cooldown and sand refills reset the player between tries.

Description:
    CheatsSection is a stateless panel part drawn with immediate-mode widgets each frame.
    Toggles read the world's DebugFlags and send DebugFlagCommand only when the value changes.
    The mana button is enabled only when the player actually has a mana pool.
"""

from __future__ import annotations

from aog.commands.debug.debug_flag_command import FROZEN_AI, GOD_MODE, DebugFlagCommand
from aog.commands.debug.debug_restore_command import (
    RESTORE_COOLDOWNS,
    RESTORE_HP,
    RESTORE_MANA,
    DebugRestoreCommand,
)
from aog.ui.debug.debug_host_protocol import DebugHostProtocol
from aog.ui.debug.imgui import ImguiContext, button, checkbox, collapsing_header


class CheatsSection:
    def draw(self, ctx: ImguiContext, host: DebugHostProtocol) -> None:
        if not collapsing_header(ctx, "Cheats", default_open=True):
            return
        flags = host.world.debug
        if flags is None:
            return
        ctx.layout.begin_row(2)
        god = checkbox(ctx, "God mode", flags.god_mode)
        frozen = checkbox(ctx, "Freeze monster AI", flags.frozen_ai)
        if god != flags.god_mode:
            host.act(DebugFlagCommand(GOD_MODE, int(god)))
        if frozen != flags.frozen_ai:
            host.act(DebugFlagCommand(FROZEN_AI, int(frozen)))
        ctx.layout.begin_row(2)
        if button(ctx, "Full heal"):
            host.act(DebugRestoreCommand(RESTORE_HP))
        has_mana = getattr(host.world.player, "mana", None) is not None
        if button(ctx, "Refill mana", enabled=has_mana):
            host.act(DebugRestoreCommand(RESTORE_MANA))
        ctx.layout.begin_row(2)
        if button(ctx, "Reset cooldowns"):
            host.act(DebugRestoreCommand(RESTORE_COOLDOWNS))
        if button(ctx, "Refill Sands of Time"):
            host.refill_sand()

"""
Classes or Structs:
    DebugPanel: The whole debug arena tool panel, drawn in immediate mode every frame.

Purpose:
    This module puts every debug tool into one scrollable panel for the debug window.
    A status block on top shows the player, the monsters and the result of the last action.
    Below it the cheat, spawn, spell, hotbar, armory and character sections follow.

Description:
    DebugPanel is a Composite of section objects that all share the draw(ctx, host) shape.
    It wraps the frame in ImguiContext.begin_frame and end_frame so callers only pass a surface.
    It runs on the main thread inside the debug playing screen's update.
"""

from __future__ import annotations

import pygame

from aog.ui.debug.debug_host_protocol import DebugHostProtocol
from aog.ui.debug.imgui import ImguiContext, label
from aog.ui.debug.sections import (
    ArmorySection,
    CharacterSection,
    CheatsSection,
    HotbarSection,
    SpawnSection,
    SpellsSection,
)

HINT = "F12 in the game window reopens this panel. Esc opens the pause menu."


class DebugPanel:
    def __init__(self) -> None:
        self.sections = [
            CheatsSection(),
            SpawnSection(),
            SpellsSection(),
            HotbarSection(),
            ArmorySection(),
            CharacterSection(),
        ]

    def run_frame(
        self, ctx: ImguiContext, surface: pygame.Surface, host: DebugHostProtocol
    ) -> None:
        ctx.begin_frame(surface)
        self.draw(ctx, host)
        ctx.end_frame()

    def draw(self, ctx: ImguiContext, host: DebugHostProtocol) -> None:
        world, style = host.world, ctx.style
        player = world.player
        max_hp = host.rules.stats.max_hp(player)
        label(ctx, "DEBUG ARENA (never saved)", style.accent)
        monsters = len(world.monsters())
        label(ctx, f"HP {player.health.hp}/{max_hp}   turn {world.turn}   monsters {monsters}")
        if host.picking is not None:
            label(ctx, f"Click a tile in the game window to spawn {host.picking}.", style.accent)
        label(ctx, host.status or HINT, style.text_dim)
        for section in self.sections:
            section.draw(ctx, host)

"""
Classes or Structs:
    SpawnSection: Debug panel section for spawning and clearing monsters.

Purpose:
    This module lets the tester put any monster from the content into the arena.
    A monster can go on a typed tile, on the next tile clicked in the game, or in a ring.
    Clearing removes every monster at once to start the next experiment.

Description:
    SpawnSection is a stateless panel part that draws immediate-mode widgets each frame.
    Its choices are kept in the ImguiContext and its actions become debug commands on the host.
    The monster list is read from the content registry, so new monsters appear automatically.
"""

from __future__ import annotations

from aog.commands.debug.debug_clear_monsters_command import DebugClearMonstersCommand
from aog.commands.debug.debug_spawn_command import DebugSpawnCommand
from aog.commands.debug.debug_spawn_ring_command import DebugSpawnRingCommand
from aog.ui.debug.debug_host_protocol import DebugHostProtocol
from aog.ui.debug.imgui import (
    ImguiContext,
    button,
    collapsing_header,
    input_int,
    label,
    selectable_list,
    slider_int,
)

MAX_DEPTH = 10
MAX_RING = 16
MAX_RADIUS = 8


class SpawnSection:
    def draw(self, ctx: ImguiContext, host: DebugHostProtocol) -> None:
        if not collapsing_header(ctx, "Spawn monsters", default_open=True):
            return
        monsters = host.rules.content.monsters
        entries = sorted((f"{m.name}  [{k}]", k) for k, m in monsters.items())
        kind = selectable_list(ctx, "spawn.kind", [(k, text) for text, k in entries], rows=8)
        depth = slider_int(ctx, "Depth", int(ctx.get("spawn.depth", 1)), 1, MAX_DEPTH)
        ctx.put("spawn.depth", depth)
        label(ctx, f"Selected: {monsters[kind].name}" if kind in monsters else "Select a monster")
        ready = kind in monsters
        self._at_tile(ctx, host, kind, depth, ready)
        self._ring(ctx, host, kind, depth, ready)
        alive = len(host.world.monsters())
        if button(ctx, f"Clear all monsters ({alive})", enabled=alive > 0):
            host.act(DebugClearMonstersCommand())

    @staticmethod
    def _at_tile(
        ctx: ImguiContext, host: DebugHostProtocol, kind: str | None, depth: int, ready: bool
    ) -> None:
        px, py = host.world.player.position.point
        ctx.layout.begin_row(2)
        x = input_int(ctx, "spawn.x", "X", int(ctx.get("spawn.tx", px + 3)))
        y = input_int(ctx, "spawn.y", "Y", int(ctx.get("spawn.ty", py)))
        ctx.put("spawn.tx", x)
        ctx.put("spawn.ty", y)
        ctx.layout.begin_row(2)
        if button(ctx, "Spawn at tile", enabled=ready) and kind is not None:
            host.act(DebugSpawnCommand(kind, x, y, depth))
        picking = host.picking is not None
        if button(ctx, "Cancel pick" if picking else "Pick tile in game", enabled=ready or picking):
            if picking:
                host.cancel_pick()
            elif kind is not None:
                host.begin_pick(kind, depth)

    @staticmethod
    def _ring(
        ctx: ImguiContext, host: DebugHostProtocol, kind: str | None, depth: int, ready: bool
    ) -> None:
        ctx.layout.begin_row(2)
        count = slider_int(ctx, "Ring count", int(ctx.get("spawn.count", 6)), 1, MAX_RING)
        radius = slider_int(ctx, "Radius", int(ctx.get("spawn.radius", 3)), 1, MAX_RADIUS)
        ctx.put("spawn.count", count)
        ctx.put("spawn.radius", radius)
        if button(ctx, f"Spawn {count} in a ring", enabled=ready) and kind is not None:
            host.act(DebugSpawnRingCommand(kind, count, radius, depth))

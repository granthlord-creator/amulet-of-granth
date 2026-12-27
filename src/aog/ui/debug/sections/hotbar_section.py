"""
Classes or Structs:
    HotbarSection: Debug panel section for choosing which known spells sit on the hotbar.

Purpose:
    This module lets the tester pick the spells shown on the HUD hotbar from the debug window.
    Learning every spell only fills the first hotbar slots, so the rest need a way on.
    It saves opening the in-game spellbook screen in the middle of a test fight.

Description:
    HotbarSection is a stateless panel part drawn with immediate-mode widgets each frame.
    Adding, removing and clearing send MemorizeSpellCommand through the host, so they are recorded.
    The list marks spells already on the hotbar with their slot order and refuses adds when full.
"""

from __future__ import annotations

from aog.commands.memorize_spell_command import MemorizeSpellCommand
from aog.components.spellbook_component import MAX_MEMORIZED
from aog.ui.debug.debug_host_protocol import DebugHostProtocol
from aog.ui.debug.imgui import ImguiContext, button, collapsing_header, label, selectable_list

LIST_ID = "hotbar.spells"


class HotbarSection:
    def draw(self, ctx: ImguiContext, host: DebugHostProtocol) -> None:
        if not collapsing_header(ctx, "Hotbar (HUD)"):
            return
        spells = host.rules.spells
        book = host.world.player.spellbook
        known = [k for k in book.known if spells.get(k) is not None] if book is not None else []
        if book is None or not known:
            label(ctx, "Learn spells first, then choose them here.", ctx.style.text_dim)
            return
        memorized = list(spells.hotbar_keys(host.world.player))
        full = len(memorized) >= MAX_MEMORIZED
        label(ctx, f"Hotbar {len(memorized)}/{MAX_MEMORIZED}   known {len(known)}")
        entries = []
        for key in known:
            spell = spells.get(key)
            name = getattr(spell, "display_name", "") or key
            mark = f"[{memorized.index(key) + 1}]" if key in memorized else "[ ]"
            entries.append((key, f"{mark} {name}"))
        chosen = selectable_list(ctx, LIST_ID, entries, rows=8)
        on_bar = chosen is not None and chosen in memorized
        text = "Remove from hotbar" if on_bar else "Add to hotbar"
        ctx.layout.begin_row(2)
        allowed = chosen is not None and (on_bar or not full)
        if button(ctx, text, widget_id="button:hotbar.toggle", enabled=allowed) and chosen:
            host.act(MemorizeSpellCommand(chosen))
        if button(ctx, "Clear hotbar", enabled=bool(memorized)):
            for key in memorized:
                host.act(MemorizeSpellCommand(key))
        if full and chosen is not None and not on_bar:
            label(ctx, "Hotbar is full: remove a spell first.", ctx.style.text_dim)

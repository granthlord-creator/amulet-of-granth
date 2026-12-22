"""
Classes or Structs:
    SpellsSection: Debug panel section for teaching the player spells.

Purpose:
    This module lets the tester learn every spell at once or pick single ones.
    Spells are read from the SpellRegistry at runtime, so new schools appear without changes here.
    Choosing which known spells sit on the hotbar is done in the HotbarSection below it.

Description:
    SpellsSection is a stateless panel part drawn with immediate-mode widgets each frame.
    Each learn action becomes a DebugLearnSpellCommand sent through the host.
    Known spells are marked in the list so progress is visible at a glance.
"""

from __future__ import annotations

from aog.commands.debug.debug_learn_spell_command import ALL_SPELLS, DebugLearnSpellCommand
from aog.ui.debug.debug_host_protocol import DebugHostProtocol
from aog.ui.debug.imgui import ImguiContext, button, collapsing_header, label, selectable_list


class SpellsSection:
    def draw(self, ctx: ImguiContext, host: DebugHostProtocol) -> None:
        if not collapsing_header(ctx, "Spells"):
            return
        spells = host.rules.spells
        keys = spells.keys
        if not keys:
            label(ctx, "No spells are registered yet.", ctx.style.text_dim)
            return
        book = host.world.player.spellbook
        known = set(book.known) if book is not None else set()
        label(ctx, f"Known {len(known & set(keys))} of {len(keys)} spells")
        if button(ctx, "Learn ALL spells"):
            host.act(DebugLearnSpellCommand(ALL_SPELLS))
        entries = []
        for key in keys:
            spell = spells.get(key)
            name = getattr(spell, "display_name", "") or key
            schools = "/".join(getattr(spell, "schools", ()) or ())
            mark = "* " if key in known else "  "
            entries.append((key, f"{mark}{name}  ({schools})" if schools else f"{mark}{name}"))
        chosen = selectable_list(ctx, "spells.list", entries, rows=8)
        if button(ctx, "Learn selected", enabled=chosen is not None and chosen not in known):
            if chosen is not None:
                host.act(DebugLearnSpellCommand(chosen))

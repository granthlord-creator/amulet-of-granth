"""
Classes or Structs:
    ArmorySection: Debug panel section for giving or equipping any item.

Purpose:
    This module is the armory of the debug arena, listing every item template by kind.
    Weapons, bows, crossbows, ammunition, armour, rings and tomes can go to the bag or be worn.
    The armory itself acts as the stash, so the small bag never has to hold every weapon.

Description:
    ArmorySection is a stateless panel part drawn with immediate-mode widgets each frame.
    Kinds come from the content registry at runtime, so new item kinds appear automatically.
    Items are given by base key through DebugGiveItemCommand or worn through DebugEquipItemCommand.
"""

from __future__ import annotations

from aog.commands.debug.debug_equip_item_command import DebugEquipItemCommand
from aog.commands.debug.debug_give_item_command import DebugGiveItemCommand
from aog.content.item_template import ItemTemplate
from aog.factories.ranked_samples import RankedSamples
from aog.factories.trinket_samples import TrinketSamples
from aog.ui.debug.debug_host_protocol import DebugHostProtocol
from aog.ui.debug.imgui import ImguiContext, button, collapsing_header, label, selectable_list

ALL_KINDS = "*"


class ArmorySection:
    def __init__(self) -> None:
        self._samples: dict[str, ItemTemplate] | None = None

    def draw(self, ctx: ImguiContext, host: DebugHostProtocol) -> None:
        if not collapsing_header(ctx, "Armory (weapons, ammo, gear)"):
            return
        content = host.rules.content
        if self._samples is None:
            self._samples = TrinketSamples.of(content.trinkets) | RankedSamples.of(content)
        items = content.items | self._samples
        kinds = sorted({t.kind for t in items.values()})
        kind_entries = [(ALL_KINDS, "all kinds")] + [(k, k) for k in kinds]
        kind = selectable_list(ctx, "armory.kind", kind_entries, rows=5, filtered=False)
        kind = kind or ALL_KINDS
        pool = [t for t in items.values() if kind == ALL_KINDS or t.kind == kind]
        pool.sort(key=lambda t: (t.kind, t.min_floor, t.base, t.tier, t.name))
        entries = [(t.key, f"{t.name}  [{t.kind}]") for t in pool]
        key = selectable_list(ctx, "armory.items", entries, rows=10)
        free = self._free_cells(host)
        if key in items:
            self._item_actions(ctx, host, items[key], free)
        else:
            label(ctx, "Select an item", ctx.style.text_dim)
        if button(ctx, f"Give all '{kind}' until the bag is full", enabled=free > 0):
            for template in pool:
                if not host.act(DebugGiveItemCommand(template.key)):
                    break

    @staticmethod
    def _item_actions(
        ctx: ImguiContext, host: DebugHostProtocol, template: ItemTemplate, free: int
    ) -> None:
        details = f"{template.kind}  atk {template.attack}  def {template.defense}"
        if template.attack_time != 100:
            details += f"  time {template.attack_time}%"
        label(ctx, details + ("  2H" if template.two_handed else ""))
        if template.trait or template.desc:
            label(ctx, (template.trait or template.desc)[:70], ctx.style.text_dim)
        if button(ctx, f"Give to bag ({free} free)", enabled=free > 0):
            host.act(DebugGiveItemCommand(template.key))
        slots = template.slots
        if not slots:
            return
        ctx.layout.begin_row(len(slots))
        for slot in slots:
            if button(ctx, f"Equip {slot}", widget_id=f"armory.equip.{slot}"):
                host.act(DebugEquipItemCommand(template.key, slot))

    @staticmethod
    def _free_cells(host: DebugHostProtocol) -> int:
        inventory = host.world.player.inventory
        return len(inventory.free_cells()) if inventory is not None else 0

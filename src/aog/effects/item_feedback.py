"""
Classes or Structs:
    ItemFeedback: Celebrates picking up, equipping, using, enchanting and identifying items.

Purpose:
    This module makes item handling feel rewarding.
    Pickups and equips sparkle gold and show the item's name over your head.
    Scrolls and potions puff in their own colour, and loot drops glitter where they land.

Description:
    ItemFeedback implements the Observer pattern by subscribing to item events on the EventBus.
    Item names come from the ItemNamingSystem so unknown items keep their disguise.
    It only touches visual state on the main thread, never the simulation.
"""

from __future__ import annotations

from aog.core.event_bus import EventBus
from aog.effects.color_math import dimmed
from aog.effects.constants import FLASH_SHARE, PLUS_GLOW, SCROLL_DUST
from aog.effects.feedback_context import FeedbackContext
from aog.effects.particle_styles import ELEMENT_STYLES, MAGIC
from aog.events.element_proc_triggered_event import ElementProcTriggeredEvent
from aog.events.gear_enchanted_event import GearEnchantedEvent
from aog.events.item_equipped_event import ItemEquippedEvent
from aog.events.item_identified_event import ItemIdentifiedEvent
from aog.events.item_picked_up_event import ItemPickedUpEvent
from aog.events.item_used_event import ItemUsedEvent
from aog.events.loot_dropped_event import LootDroppedEvent
from aog.rendering.camera import Camera
from aog.rendering.constants import CYAN, GOLD


class ItemFeedback:
    def __init__(self, bus: EventBus, context: FeedbackContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(ItemEquippedEvent, self.on_gain),
            bus.subscribe(ItemPickedUpEvent, self.on_gain),
            bus.subscribe(ItemUsedEvent, self.on_use),
            bus.subscribe(GearEnchantedEvent, self.on_enchant),
            bus.subscribe(ItemIdentifiedEvent, self.on_identify),
            bus.subscribe(ElementProcTriggeredEvent, self.on_proc),
            bus.subscribe(LootDroppedEvent, self.on_loot),
        ]

    def on_gain(self, event: ItemEquippedEvent | ItemPickedUpEvent) -> None:
        cx, cy = self._c.center(event.eid)
        source = self._c.source
        self._c.effects.burst(cx, cy, GOLD, 16, 120, size=2, life=0.5)
        self._c.effects.text(
            cx, cy - 22, source.rules.naming.name(source.world, event.item_key), GOLD, 22, 1.2
        )

    def on_use(self, event: ItemUsedEvent) -> None:
        cx, cy = self._c.center(event.eid)
        content = self._c.source.rules.content
        item = content.item(event.item_key)
        if item.kind == "scroll":
            color = SCROLL_DUST
        elif item.kind == "tome":
            color = item.color
        else:
            look = self._c.source.world.identification.appearance[item.key]
            color = content.appearances.potion_looks[look].color
        self._c.effects.burst(cx, cy, color, 18, 140, size=2, life=0.6)
        self._c.notice.show(event.item_key, item.name)

    def on_enchant(self, event: GearEnchantedEvent) -> None:
        cx, cy = self._c.center(event.eid)
        elements = self._c.source.rules.content.elements
        color = elements[event.enchantment].color if event.enchantment in elements else PLUS_GLOW
        self._c.effects.ring(cx, cy, 0.3)
        self._c.effects.burst(cx, cy, color, 36, 200, size=3, life=0.8, style=MAGIC)
        self._c.effects.flash(cx, cy, dimmed(color, FLASH_SHARE), 5.0, 0.6)

    def on_identify(self, event: ItemIdentifiedEvent) -> None:
        cx, cy = self._c.center(event.eid)
        name = self._c.source.rules.content.item(event.item_key).name
        self._c.effects.text(cx, cy - 22, name, CYAN, 22, 1.8)

    def on_proc(self, event: ElementProcTriggeredEvent) -> None:
        cx, cy = self._c.center(event.eid)
        color = self._c.source.rules.content.elements[event.element].color
        style = ELEMENT_STYLES.get(event.element, MAGIC)
        self._c.effects.burst(cx, cy, color, 16, 190, size=3, life=0.6, style=style, spread=8)
        self._c.effects.flash(cx, cy, dimmed(color, FLASH_SHARE), 3.5, 0.3)

    def on_loot(self, event: LootDroppedEvent) -> None:
        cx, cy = Camera.tile_center(event.x, event.y)
        self._c.effects.burst(cx, cy, GOLD, 18, 160, size=2, life=0.6)

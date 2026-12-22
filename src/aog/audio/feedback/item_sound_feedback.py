"""
Classes or Structs:
    ItemSoundFeedback: Plays the sounds of picking up, equipping, using and enchanting items.

Purpose:
    This module makes handling loot feel tactile and rewarding.
    Weapons scrape from their sheaths, armour buckles on, potions are gulped and scrolls crackle.
    Enchantments, identifications and elemental procs ring with magic.

Description:
    ItemSoundFeedback implements the Observer pattern by subscribing to item events on the EventBus.
    It reads item kinds from the content registry to tell weapons from armour and potions from
    scrolls.
    It only reads the world and runs on the main thread.
"""

from __future__ import annotations

from aog.audio.feedback.sound_context import SoundContext
from aog.audio.sound_cue import SoundCue
from aog.core.event_bus import EventBus
from aog.core.item_key import ItemKey
from aog.events.element_proc_triggered_event import ElementProcTriggeredEvent
from aog.events.gear_enchanted_event import GearEnchantedEvent
from aog.events.item_equipped_event import ItemEquippedEvent
from aog.events.item_identified_event import ItemIdentifiedEvent
from aog.events.item_picked_up_event import ItemPickedUpEvent
from aog.events.item_used_event import ItemUsedEvent
from aog.events.loot_dropped_event import LootDroppedEvent

BLADE_KINDS = frozenset({"weapon"})


class ItemSoundFeedback:
    def __init__(self, bus: EventBus, context: SoundContext) -> None:
        self._c = context
        self.subscriptions = [
            bus.subscribe(ItemPickedUpEvent, self.on_pickup),
            bus.subscribe(ItemEquippedEvent, self.on_equip),
            bus.subscribe(ItemUsedEvent, self.on_use),
            bus.subscribe(GearEnchantedEvent, self.on_enchant),
            bus.subscribe(ItemIdentifiedEvent, self.on_identify),
            bus.subscribe(ElementProcTriggeredEvent, self.on_proc),
            bus.subscribe(LootDroppedEvent, self.on_loot),
        ]

    def _kind(self, item_key: str) -> str:
        return self._c.source.rules.content.item(ItemKey.base_of(item_key)).kind

    def on_pickup(self, event: ItemPickedUpEvent) -> None:
        self._c.play(SoundCue.PICKUP)

    def on_equip(self, event: ItemEquippedEvent) -> None:
        weapon = self._kind(event.item_key) in BLADE_KINDS
        self._c.play(SoundCue.EQUIP_WEAPON if weapon else SoundCue.EQUIP_ARMOR)

    def on_use(self, event: ItemUsedEvent) -> None:
        scroll = self._kind(event.item_key) in ("scroll", "tome")
        self._c.play(SoundCue.SCROLL if scroll else SoundCue.POTION)

    def on_enchant(self, event: GearEnchantedEvent) -> None:
        self._c.play(SoundCue.ENCHANT)

    def on_identify(self, event: ItemIdentifiedEvent) -> None:
        self._c.play(SoundCue.IDENTIFY, 0.8)

    def on_proc(self, event: ElementProcTriggeredEvent) -> None:
        self._c.play_at(SoundCue.ELEMENT_PROC, event.eid)

    def on_loot(self, event: LootDroppedEvent) -> None:
        self._c.play_at_tile(SoundCue.LOOT_DROP, event.x, event.y)

"""
Classes or Structs:
    ItemSoundFeedback: Plays the sounds of taking, moving, dropping, wearing and using items.

Purpose:
    This module makes handling loot feel tactile and rewarding.
    Every item answers with the sound of its own material when it is taken, moved or dropped.
    Enchantments, identifications and elemental procs ring with magic.

Description:
    ItemSoundFeedback implements the Observer pattern by subscribing to item events on the EventBus.
    It asks the ItemSoundSelector Strategy which cue fits an item, and the bag screen calls on_grab.
    It only reads the world and runs on the main thread.
"""

from __future__ import annotations

from aog.audio.feedback.item_material import ItemSoundSelector
from aog.audio.feedback.sound_context import SoundContext
from aog.audio.sound_cue import SoundCue
from aog.content.item_template import ItemTemplate
from aog.core.event_bus import EventBus
from aog.events.element_proc_triggered_event import ElementProcTriggeredEvent
from aog.events.gear_enchanted_event import GearEnchantedEvent
from aog.events.item_destroyed_event import ItemDestroyedEvent
from aog.events.item_dropped_event import ItemDroppedEvent
from aog.events.item_equipped_event import ItemEquippedEvent
from aog.events.item_identified_event import ItemIdentifiedEvent
from aog.events.item_moved_event import ItemMovedEvent
from aog.events.item_picked_up_event import ItemPickedUpEvent
from aog.events.item_unequipped_event import ItemUnequippedEvent
from aog.events.item_used_event import ItemUsedEvent
from aog.events.loot_dropped_event import LootDroppedEvent

POUCH_VOLUME = 0.45
GRAB_VOLUME = 0.6
PLACE_VOLUME = 0.55
BREAK_VOLUME = 0.7


class ItemSoundFeedback:
    def __init__(self, bus: EventBus, context: SoundContext) -> None:
        self._c = context
        self._selector = ItemSoundSelector()
        self.subscriptions = [
            bus.subscribe(ItemPickedUpEvent, self.on_pickup),
            bus.subscribe(ItemDroppedEvent, self.on_drop),
            bus.subscribe(ItemDestroyedEvent, self.on_destroy),
            bus.subscribe(ItemMovedEvent, self.on_move),
            bus.subscribe(ItemEquippedEvent, self.on_equip),
            bus.subscribe(ItemUnequippedEvent, self.on_unequip),
            bus.subscribe(ItemUsedEvent, self.on_use),
            bus.subscribe(GearEnchantedEvent, self.on_enchant),
            bus.subscribe(ItemIdentifiedEvent, self.on_identify),
            bus.subscribe(ElementProcTriggeredEvent, self.on_proc),
            bus.subscribe(LootDroppedEvent, self.on_loot),
        ]

    def _item(self, item_key: str) -> ItemTemplate:
        return self._c.source.rules.content.item(item_key)

    def on_grab(self, item_key: str) -> None:
        """The player took hold of an item on the bag screen."""
        self._c.play(self._selector.take(self._item(item_key)), GRAB_VOLUME)

    def on_pickup(self, event: ItemPickedUpEvent) -> None:
        self._c.play(SoundCue.PICKUP, POUCH_VOLUME)
        self._c.play(self._selector.take(self._item(event.item_key)))

    def on_drop(self, event: ItemDroppedEvent) -> None:
        self._c.play(self._selector.drop(self._item(event.item_key)))

    def on_destroy(self, event: ItemDestroyedEvent) -> None:
        self._c.play(self._selector.drop(self._item(event.item_key)))
        self._c.play(SoundCue.DEATH_BONES, BREAK_VOLUME)

    def on_move(self, event: ItemMovedEvent) -> None:
        self._c.play(self._selector.drop(self._item(event.item_key)), PLACE_VOLUME)

    def on_equip(self, event: ItemEquippedEvent) -> None:
        self._c.play(self._selector.equip(self._item(event.item_key)))

    def on_unequip(self, event: ItemUnequippedEvent) -> None:
        self._c.play(self._selector.take(self._item(event.item_key)))

    def on_use(self, event: ItemUsedEvent) -> None:
        scroll = self._item(event.item_key).kind in ("scroll", "tome")
        self._c.play(SoundCue.SCROLL if scroll else SoundCue.POTION)

    def on_enchant(self, event: GearEnchantedEvent) -> None:
        self._c.play(SoundCue.ENCHANT)

    def on_identify(self, event: ItemIdentifiedEvent) -> None:
        self._c.play(SoundCue.IDENTIFY, 0.8)

    def on_proc(self, event: ElementProcTriggeredEvent) -> None:
        self._c.play_at(SoundCue.ELEMENT_PROC, event.eid)

    def on_loot(self, event: LootDroppedEvent) -> None:
        self._c.play_at_tile(SoundCue.LOOT_DROP, event.x, event.y)

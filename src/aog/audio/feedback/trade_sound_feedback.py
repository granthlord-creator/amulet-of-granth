"""
Classes or Structs:
    TradeSoundFeedback: Lets coins clink when gold changes hands.

Purpose:
    This module gives gold a sound of its own.
    The player hears that a pile was picked up without looking at the purse.
    A purchase also sounds like the thing that was bought.

Description:
    TradeSoundFeedback is an Observer that reuses the clinking cues of loot.
    The ItemSoundSelector picks the sound of the bought item.
    Playing a sound never blocks, because the audio service owns the channels.
"""

from __future__ import annotations

from aog.audio.feedback.item_material import ItemSoundSelector
from aog.audio.feedback.sound_context import SoundContext
from aog.audio.sound_cue import SoundCue
from aog.core.event_bus import EventBus
from aog.events.gold_changed_event import GoldChangedEvent
from aog.events.item_bought_event import ItemBoughtEvent
from aog.events.time_sand_bought_event import TimeSandBoughtEvent

COIN_VOLUME = 0.7


class TradeSoundFeedback:
    def __init__(self, bus: EventBus, context: SoundContext) -> None:
        self._c = context
        self._selector = ItemSoundSelector()
        self.subscriptions = [
            bus.subscribe(GoldChangedEvent, self.on_gold),
            bus.subscribe(ItemBoughtEvent, self.on_bought),
            bus.subscribe(TimeSandBoughtEvent, self.on_sand),
        ]

    def on_gold(self, event: GoldChangedEvent) -> None:
        cue = SoundCue.LOOT_DROP if event.amount > 0 else SoundCue.PICKUP
        self._c.play(cue, COIN_VOLUME)

    def on_bought(self, event: ItemBoughtEvent) -> None:
        item = self._c.source.rules.content.item(event.item_key)
        self._c.play(self._selector.take(item))

    def on_sand(self, event: TimeSandBoughtEvent) -> None:
        self._c.play(SoundCue.ENCHANT, COIN_VOLUME)

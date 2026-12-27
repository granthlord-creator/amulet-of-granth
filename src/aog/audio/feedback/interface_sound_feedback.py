"""
Classes or Structs:
    InterfaceSoundFeedback: Plays a dull knock when the game refuses an action.

Purpose:
    This module lets the player hear that a key or click was understood but not possible.
    A full bag, a spell on cooldown and empty sand all answer with the same soft sound.
    Without it a refused action is easy to mistake for a missed key press.

Description:
    InterfaceSoundFeedback is an Observer subscribed to ActionRefusedEvent on the EventBus.
    Repeats are limited by the cooldown of the cue, so holding a key does not rattle.
    It runs on the main thread and never touches the world.
"""

from __future__ import annotations

from aog.audio.feedback.sound_context import SoundContext
from aog.audio.sound_cue import SoundCue
from aog.core.event_bus import EventBus
from aog.events.action_refused_event import ActionRefusedEvent


class InterfaceSoundFeedback:
    def __init__(self, bus: EventBus, context: SoundContext) -> None:
        self._c = context
        self.subscriptions = [bus.subscribe(ActionRefusedEvent, self.on_refused)]

    def on_refused(self, event: ActionRefusedEvent) -> None:
        self._c.play(SoundCue.UI_DENIED)

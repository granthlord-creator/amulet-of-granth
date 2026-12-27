"""
Classes or Structs:
    CombatSoundFeedback: Plays the sounds of hits, misses, deaths and cleaves.

Purpose:
    This module makes every exchange of blows heavy, crunchy and readable by ear.
    Hits layer the weapon, the target's body and the player's armour, and crits add gore.
    Kills end with a body hitting the stone, and the hero's death tolls a bell.

Description:
    CombatSoundFeedback implements the Observer pattern by subscribing to combat events on the
    EventBus.
    It asks the HitSoundSelector Strategy for layers and plays them through the SoundContext.
    It only reads the world and runs on the main thread.
"""

from __future__ import annotations

from aog.audio.feedback.hit_sound_selector import HitSoundSelector
from aog.audio.feedback.sound_context import SoundContext
from aog.audio.sound_cue import SoundCue
from aog.core.event_bus import EventBus
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.attack_missed_event import AttackMissedEvent
from aog.events.cleave_swung_event import CleaveSwungEvent
from aog.events.entity_died_event import EntityDiedEvent


class CombatSoundFeedback:
    def __init__(self, bus: EventBus, context: SoundContext) -> None:
        self._c = context
        self._selector = HitSoundSelector()
        self.subscriptions = [
            bus.subscribe(AttackHitEvent, self.on_hit),
            bus.subscribe(AttackMissedEvent, self.on_miss),
            bus.subscribe(EntityDiedEvent, self.on_death),
            bus.subscribe(CleaveSwungEvent, self.on_cleave),
        ]

    def on_hit(self, event: AttackHitEvent) -> None:
        attacker, defender = self._c.entity(event.attacker), self._c.entity(event.defender)
        for cue, volume in self._selector.hit_layers(attacker, defender, event.crit):
            self._c.play_at(cue, event.defender, volume)

    def on_miss(self, event: AttackMissedEvent) -> None:
        dodged = self._c.entity(event.defender).is_player
        self._c.play_at(SoundCue.DODGE if dodged else SoundCue.MISS, event.defender)

    def on_death(self, event: EntityDiedEvent) -> None:
        cue = self._selector.death_cue(self._c.entity(event.eid))
        if cue is SoundCue.PLAYER_DEATH:
            self._c.play(cue)
        else:
            self._c.play_at(cue, event.eid)

    def on_cleave(self, event: CleaveSwungEvent) -> None:
        self._c.play_at(SoundCue.CLEAVE, event.eid)

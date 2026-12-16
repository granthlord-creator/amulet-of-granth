"""
Classes or Structs:
    FakeSource: Minimal world source holding a world and the game rules.

Purpose:
    This module checks that game events turn into the right sounds and music.
    It plays real turns through the timeline and listens with a silent audio service.
    It catches broken mappings, such as a weapon or monster with no sound.

Description:
    The tests subscribe the sound feedback Observers to a fresh EventBus with a NullAudioService.
    The HitSoundSelector is checked directly for weapon, body, armour and death cues.
    The MusicDirector test checks that floor 1 plays the Ashen Halls and other floors fade out.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.audio.feedback import SOUND_FEEDBACK, MusicDirector, SoundContext
from aog.audio.feedback.hit_sound_selector import HitSoundSelector
from aog.audio.music_track import MusicTrack
from aog.audio.null_audio_service import NullAudioService
from aog.audio.sound_cue import SoundCue
from aog.core.event_bus import EventBus
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.entity_died_event import EntityDiedEvent
from aog.systems.game_rules import GameRules


@dataclass(slots=True)
class FakeSource:
    world: World
    rules: GameRules


def test_music_director_follows_the_floor() -> None:
    audio = NullAudioService()
    director = MusicDirector(audio)
    director.update(1)
    assert audio.music is MusicTrack.ASHEN_HALLS
    director.update(2)
    assert audio.music is None
    director.update(1)
    director.stop()
    assert audio.music is None


def test_selector_layers_weapon_armor_and_gore(kit) -> None:
    world = kit.world(3)
    player = world.player
    monster = world.monsters()[0]
    selector = HitSoundSelector()
    player.equipment.slots["hand1"] = "war_axe+2"
    layers = dict(selector.hit_layers(player, monster, crit=True))
    assert SoundCue.HIT_AXE in layers
    if monster.monster.kind not in ("skeleton", "frost_wraith"):
        assert SoundCue.CRIT_GORE in layers
    player.equipment.slots["armor"] = "chainmail"
    assert selector.armor_cue(player) is SoundCue.HURT_MAIL
    assert selector.death_cue(player) is SoundCue.PLAYER_DEATH


def test_every_monster_kind_has_sounds(kit) -> None:
    from aog.audio.feedback.constants import MONSTER_ATTACKS

    assert set(kit.content.monsters) <= set(MONSTER_ATTACKS)


def test_events_reach_the_audio_service(kit) -> None:
    world = kit.world(5)
    bus, audio = EventBus(), NullAudioService()
    context = SoundContext(FakeSource(world, kit.rules), audio)
    feedback = [kind(bus, context) for kind in SOUND_FEEDBACK]
    monster = world.monsters()[0]
    bus.publish(AttackHitEvent(world.player.eid, monster.eid, 5, False, 0))
    bus.publish(EntityDiedEvent(monster.eid))
    assert len(audio.played) >= 2
    assert audio.played[-1] in (SoundCue.DEATH_BODY, SoundCue.DEATH_BONES, SoundCue.DEATH_SPECTRAL)
    for observer in feedback:
        for subscription in observer.subscriptions:
            subscription.close()

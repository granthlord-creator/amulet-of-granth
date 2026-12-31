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

from aog.audio.feedback import (
    SOUND_FEEDBACK,
    FloorMusicSelector,
    MusicDirector,
    SoundContext,
)
from aog.audio.feedback.item_material import ItemMaterial, ItemSoundSelector
from aog.audio.feedback.hit_sound_selector import HitSoundSelector
from aog.audio.feedback.status_sound_feedback import StatusSoundFeedback
from aog.audio.music_track import MusicTrack
from aog.audio.null_audio_service import NullAudioService
from aog.audio.sound_cue import SoundCue
from aog.core.event_bus import EventBus
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.entity_died_event import EntityDiedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.factories.champion_promoter import ChampionPromoter
from aog.systems.game_rules import GameRules


@dataclass(slots=True)
class FakeSource:
    world: World
    rules: GameRules


def test_music_director_plays_on_every_floor(kit) -> None:
    audio = NullAudioService()
    director = MusicDirector(audio, FloorMusicSelector(kit.content))
    heard = []
    for floor in range(1, kit.content.last_floor + 1):
        director.update(floor)
        assert audio.music is not None
        heard.append(audio.music)
    order = list(MusicTrack)
    assert heard[0] is MusicTrack.ASHEN_HALLS
    assert heard == sorted(heard, key=order.index)
    assert set(heard) == set(order)
    assert heard.count(MusicTrack.ASHEN_BOSS) == 1 and heard[-1] is MusicTrack.CRYPT_HALL
    assert heard[14:16] == [MusicTrack.ASHEN_BOSS, MusicTrack.CRYPT_PROCESSION]
    director.update(1)
    director.stop()
    assert audio.music is None


def test_selector_layers_weapon_armor_and_gore(kit) -> None:
    world = kit.world(3)
    player = world.player
    monster = world.monsters()[0]
    selector = HitSoundSelector()
    player.equipment.slots["hand1"] = "iron_axe+2"
    layers = dict(selector.hit_layers(player, monster, crit=True))
    assert SoundCue.HIT_AXE in layers
    if monster.monster.kind not in ("skeleton", "frost_wraith"):
        assert SoundCue.CRIT_GORE in layers
    player.equipment.slots["armor"] = "iron_chainmail"
    assert selector.armor_cue(player) is SoundCue.HURT_MAIL
    assert selector.death_cue(player) is SoundCue.PLAYER_DEATH


def test_items_sound_like_what_they_are_made_of(kit) -> None:
    selector, item = ItemSoundSelector(), kit.content.item
    expected = {
        "rusty_sword": ItemMaterial.BLADE,
        "iron_mace+2": ItemMaterial.BLUNT,
        "iron_axe": ItemMaterial.AXE,
        "oak_longbow": ItemMaterial.BOW,
        "arrows": ItemMaterial.AMMO,
        "potion_healing": ItemMaterial.POTION,
        "scroll_fog": ItemMaterial.PAPER,
        "tome_spark": ItemMaterial.BOOK,
        "iron_chainmail": ItemMaterial.METAL,
        "hide_jerkin": ItemMaterial.CLOTH,
        "copper_ring": ItemMaterial.TRINKET,
    }
    for key, material in expected.items():
        assert selector.material(item(key)) is material


def test_handling_a_potion_is_heard(kit) -> None:
    world = kit.world(5)
    bus, audio = EventBus(), NullAudioService()
    context = SoundContext(FakeSource(world, kit.rules), audio)
    feedback = [kind(bus, context) for kind in SOUND_FEEDBACK]
    index = kit.put(world, "potion_healing")
    free = world.player.inventory.cells.index(None)
    bus.publish_all(kit.perform(world, "inv_move", index, free))
    assert audio.played == [SoundCue.DROP_POTION]
    bus.publish_all(kit.perform(world, "drop_inv", free))
    assert audio.played == [SoundCue.DROP_POTION] * 2
    assert feedback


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


def test_the_end_of_a_champion_is_heard(kit) -> None:
    world = kit.open_field(kit.world(5))
    bus, audio = EventBus(), NullAudioService()
    context = SoundContext(FakeSource(world, kit.rules), audio)
    feedback = [kind(bus, context) for kind in SOUND_FEEDBACK]
    x, y = world.player.position.point
    orc = kit.place(world, "orc", (x + 2, y))
    ChampionPromoter(kit.content).crown(orc, 8, "volatile", ())
    events = []
    kit.rules.combat.spell_hit(world, world.player, orc, 9999, events)
    bus.publish_all(events)
    assert audio.played.count(SoundCue.REMAINS_SWELL) == 1
    assert SoundCue.ELEMENT_PROC not in audio.played
    audio.played.clear()
    events = []
    for _ in range(3):
        kit.rules.zones.tick(world, events)
    bus.publish_all(events)
    assert audio.played.count(SoundCue.REMAINS_BURST) == 1
    audio.played.clear()
    bus.publish_all([StatusAppliedEvent(world.player.eid, "took_back", 0)])
    assert audio.played == [SoundCue.REWIND]
    assert feedback


def test_a_bad_effect_on_the_hero_never_sounds_like_a_good_one(kit) -> None:
    world = kit.open_field(kit.world(5))
    bus, audio = EventBus(), NullAudioService()
    feedback = StatusSoundFeedback(bus, SoundContext(FakeSource(world, kit.rules), audio))
    x, y = world.player.position.point
    orc = kit.place(world, "orc", (x + 2, y))
    afflictions = kit.rules.afflictions

    def heard(target, key: str, dot: bool = False) -> list[SoundCue]:
        audio.played.clear()
        events = []
        if dot:
            afflictions.apply_dot(target, key, 2, 3, events)
        else:
            afflictions.apply_condition(target, key, 3, events)
        bus.publish_all(events)
        return audio.played[:]

    for key in ("slowed", "frozen", "rooted", "grasped"):
        assert heard(world.player, key) == [SoundCue.STATUS_BAD]
    for kind in ("burn", "rot", "venom", "blood"):
        assert heard(world.player, kind, dot=True) == [SoundCue.STATUS_BAD]
    assert heard(world.player, "hasted") == [SoundCue.STATUS_BUFF]
    # Rooting or burning an enemy is still good news.
    assert heard(orc, "rooted") == [SoundCue.STATUS_BUFF]
    assert heard(orc, "burn", dot=True) == [SoundCue.STATUS_BUFF]
    assert feedback

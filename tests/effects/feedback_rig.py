"""
Classes or Structs:
    FeedbackRig: A real session with the observers of spells, abilities, missiles and blows.

Purpose:
    Tests of drawn effects need the same wiring as the running game.
    This helper builds it around a clear field, without a window or sound.
    It lets a test act and then look at what is on the stage.

Description:
    FeedbackRig owns a GameSession, its EventBus and the observers.
    Act performs one recorded command, and run lets time pass in small steps.
    Pictures are never drawn here, so no display is needed.
"""

from __future__ import annotations

import random

from aog.commands.command_factory import CommandFactory
from aog.core.event_bus import EventBus
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.effects.ability_feedback import AbilityFeedback
from aog.effects.combat_feedback import CombatFeedback
from aog.effects.echo_feedback import EchoFeedback
from aog.effects.effects_layer import EffectsLayer
from aog.effects.element_style_book import ElementStyleBook
from aog.effects.faith_feedback import FaithFeedback
from aog.effects.feedback_context import FeedbackContext
from aog.effects.impact_tracker import ImpactTracker
from aog.effects.magic_feedback import MagicFeedback
from aog.effects.projectile_feedback import ProjectileFeedback
from aog.effects.spell_feedback import SpellFeedback
from aog.effects.crypt_feedback import CryptFeedback
from aog.effects.status_feedback import StatusFeedback
from aog.effects.time_feedback import TimeFeedback
from aog.effects.vfx import EffectStage
from aog.states.playing.game_session import GameSession

FRAME = 1 / 30
OBSERVERS = (
    CombatFeedback,
    StatusFeedback,
    CryptFeedback,
    MagicFeedback,
    TimeFeedback,
    EchoFeedback,
    ProjectileFeedback,
    SpellFeedback,
    AbilityFeedback,
    FaithFeedback,
)


class FeedbackRig:
    def __init__(self, kit, class_key: str = "warrior", seed: int = 3) -> None:
        rng = random.Random(1)
        self.kit = kit
        timeline, self.bus = kit.timeline(seed, class_key), EventBus()
        self.session = GameSession(timeline, self.bus, EffectsLayer(rng), ImpactTracker(rng))
        s = self.session
        context = FeedbackContext(
            s,
            s.effects,
            s.impact,
            s.visuals,
            s.banner,
            s.notice,
            ElementStyleBook(kit.content),
            s.stage,
            s.shots,
        )
        self.observers = [kind(self.bus, context) for kind in OBSERVERS]
        kit.open_field(self.world)
        s.sync(snap=True)

    @property
    def world(self) -> World:
        return self.session.world

    @property
    def stage(self) -> EffectStage:
        return self.session.stage

    def foe(self, dx: int, dy: int, kind: str = "orc", hp: int = 500) -> Entity:
        x, y = self.world.player.position.point
        foe = self.kit.place(self.world, kind, (x + dx, y + dy))
        foe.health.hp = hp
        self.session.sync(snap=True)
        return foe

    def act(self, *record: str | int) -> bool:
        return self.session.act(CommandFactory.from_record(list(record)))

    def cast(self, spell: str, dx: int = 0, dy: int = 0) -> None:
        """Cast until the spell does not fizzle."""
        hero = self.world.player
        hero.spellbook.learn(spell)
        hero.progression.stats["int"] = 40
        for _ in range(30):
            self.world.cooldowns[spell] = 0
            hero.mana.maximum = hero.mana.current = 999
            hero.health.hp = 500
            x, y = hero.position.point
            self.act("cast", spell, x + dx, y + dy)
            if self.shown() or self.stage.flights:
                return
        raise AssertionError(f"{spell} was never cast")

    def shown(self) -> set[str]:
        """The effects on the stage, without blood and the glow of the hands."""
        keys = {t.track.key for t in self.stage.tracks}
        return {k for k in keys if not k.startswith(("gore", "cast"))}

    def run(self, seconds: float) -> None:
        for _ in range(round(seconds / FRAME)):
            self.session.update(FRAME)

"""
Classes or Structs:
    DeathReport: Frozen story of how the hero died, ready to be shown.

Purpose:
    This module answers what killed the hero, with which damage, and how it came to that.
    A death that is understood teaches something, and one out of nowhere only annoys.
    The words are made here, so the screen only has to place them.

Description:
    DeathReport is built from the WoundBook, the content and the Time Sands that were left.
    The killer is the first wound that left no health, even when others followed that turn.
    It only reads the world, and names keep or lose their article like in the message log.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.content_registry import ContentRegistry
from aog.ecs.world import World
from aog.ecs.wound import Wound
from aog.systems.wound_rules import ATTACK, YOURSELF

ROWS = 7
TICK_KILLERS = {"fire": "flames", "blood": "blood loss"}


@dataclass(frozen=True, slots=True)
class DeathReport:
    killer: str
    blow: str
    facts: tuple[str, ...]
    rows: tuple[Wound, ...]
    sprite: str = ""

    @classmethod
    def of(cls, world: World, content: ContentRegistry, sand: int) -> DeathReport:
        book, facts = world.wounds, cls._facts(world, content, sand)
        rows = tuple(book.recent(ROWS))
        if book.fatal is None:
            return cls("Nobody saw how it ended.", "", facts, rows)
        fatal = book.wounds[book.fatal]
        killer, blow = cls._killer(fatal, content), cls._blow(fatal)
        return cls(killer, blow, facts, rows, fatal.sprite)

    @staticmethod
    def _killer(wound: Wound, content: ContentRegistry) -> str:
        if wound.tick:
            means = TICK_KILLERS.get(wound.kind, wound.cause.lower())
            if not wound.source:
                return f"Killed by {means}"
            if wound.source == YOURSELF:
                return f"Killed by {means} of their own making"
            return f"Killed by {means} from {DeathReport._named(wound, content)}"
        if wound.source == YOURSELF:
            return f"Slain by their own {wound.cause}"
        if not wound.source:
            return f"Slain by {wound.cause}"
        return f"Slain by {DeathReport._named(wound, content)}"

    @staticmethod
    def _named(wound: Wound, content: ContentRegistry) -> str:
        """The attacker with an article, which bosses and those called The don't need."""
        template = content.monsters.get(wound.sprite)
        if wound.source.startswith("The ") or (template is not None and template.boss):
            return wound.source
        return f"{'an' if wound.source[0] in 'AEIOU' else 'a'} {wound.source}"

    @staticmethod
    def _blow(wound: Wound) -> str:
        means = "The last blow" if wound.cause == ATTACK else wound.cause
        means = "A critical hit" if wound.crit else means
        dealt = f"{means} did {wound.amount} {wound.kind} damage"
        return f"{dealt}. You had {wound.before} health."

    @staticmethod
    def _facts(world: World, content: ContentRegistry, sand: int) -> tuple[str, ...]:
        progress = world.hero.progression
        race, klass = content.races[progress.race_key], content.classes[progress.class_key]
        kills = f"{world.kills} kill{'s' * (world.kills != 1)}"
        sands = f"{sand or 'no'} Time Sand{'s' * (sand != 1)} left"
        return (
            f"Level {progress.level} {race.name} {klass.name}",
            f"{content.place_name(world.floor)}, turn {world.turn}, {kills}, {sands}",
        )

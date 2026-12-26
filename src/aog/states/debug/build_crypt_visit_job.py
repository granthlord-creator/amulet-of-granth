"""
Classes or Structs:
    BuildCryptVisitJob: Background job that prepares a visit to the Crypts.

Purpose:
    This module builds the Dungeon and the Crypts off the main thread.
    Both branches are generated at once, which takes a moment.
    The window keeps drawing in the meantime.

Description:
    BuildCryptVisitJob implements BaseJob around CryptVisitFactory.create.
    It carries only the seed, the ReadyHero and the shared immutable rules.
    The main thread adopts the returned Timeline as the live run.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.content.ready_hero import ReadyHero
from aog.states.debug.crypt_visit_factory import CryptVisitFactory
from aog.timeline.timeline import Timeline


class BuildCryptVisitJob(BaseJob[Timeline]):
    def __init__(self, factory: CryptVisitFactory, seed: int, hero: ReadyHero) -> None:
        self._factory = factory
        self._seed = seed
        self._hero = hero

    @property
    def key(self) -> str:
        return f"crypt-visit-{self._hero.key}-{self._seed}"

    def run(self, token: CancellationToken) -> Timeline:
        return self._factory.create(self._seed, self._hero)

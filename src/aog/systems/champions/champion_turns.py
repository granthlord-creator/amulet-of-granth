"""
Classes or Structs:
    ChampionTurns: What a Champion's powers do as time passes.

Purpose:
    This module runs the powers that build up from turn to turn.
    A frenzied Champion speeds up for as long as it chases without hurting anyone.
    A timeworn one remembers where it was, so its death can be taken back.

Description:
    ChampionTurns is a stateless helper called once a turn by the StatusSystem.
    Both powers only write to the ChampionComponent, which every rewind restores.
    The remembered past is a tuple, so snapshots can share it safely.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.champions.constants import FRENZY_MAX, REWIND_TURNS


class ChampionTurns:
    @staticmethod
    def tick(world: World, monster: Entity) -> None:
        champion = monster.monster.champion if monster.monster is not None else None
        if champion is None or not monster.alive:
            return
        if champion.has("frenzied"):
            chasing = monster.awareness.aware and world.spotted(monster)
            champion.pace = min(FRENZY_MAX, champion.pace + 1) if chasing else 0
        if champion.has("timeworn") and not champion.returned:
            now = (monster.position.point, monster.health.hp)
            champion.past = (*champion.past, now)[-REWIND_TURNS:]

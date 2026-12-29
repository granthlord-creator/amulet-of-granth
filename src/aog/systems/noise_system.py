"""
Classes or Structs:
    NoiseSystem: Wakes sleeping monsters near a loud noise.

Purpose:
    This module makes a fight next to a sleeping monster a risk.
    Melee blows and damaging spells are loud, while arrows and backstabs stay quiet.
    A woken monster knows where the player is and attacks at once.

Description:
    NoiseSystem is a stateless helper that the combat and spell rules call after a loud hit.
    Only sleepers react, because everyone else already has a normal chance to notice the player.
    Monsters are visited in world order and no dice are rolled, so replays stay exact.
"""

from __future__ import annotations

from aog.content.constants import SLEEPING
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.world import World
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.systems.constants import FIGHT_NOISE_RANGE
from aog.systems.faith.silence_rules import SilenceRules


class NoiseSystem:
    @staticmethod
    def ring(world: World, source: Point, events: list[BaseEvent]) -> None:
        """A loud noise at a tile: every sleeper in earshot wakes up and attacks."""
        if SilenceRules.muted(world, source):
            return
        for monster in world.monsters():
            assert monster.monster is not None
            pastime, (x, y) = monster.monster.pastime, monster.position.point
            if pastime.kind != SLEEPING or monster.awareness.aware:
                continue
            if max(abs(x - source[0]), abs(y - source[1])) > FIGHT_NOISE_RANGE:
                continue
            pastime.settle()
            monster.awareness.notice(world.player.position.point)
            events.append(MonsterNoticedEvent(monster.eid))
            seen = world.is_visible(x, y)
            text = f"The noise wakes the {monster.name}!" if seen else "The noise wakes something!"
            world.log(text, heard=True)

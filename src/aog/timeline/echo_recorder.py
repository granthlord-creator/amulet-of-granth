"""
Classes or Structs:
    EchoRecorder: Turns rewound commands into the recording an Echo will replay.

Purpose:
    This module remembers what the player did in the turns they are about to erase.
    Several rewinds in a row add up to one longer recording, so they make a single Echo.
    A recording stops at the stairs, because an Echo cannot follow you to another floor.

Description:
    EchoRecorder reads each command's save record and the world as it was before the command.
    A table maps the record tags an Echo can repeat, and every other action becomes a rest.
    The player is copied, so later changes to the restored world never reach the recording.
"""

from __future__ import annotations

from itertools import takewhile

from aog.commands.base_command import BaseCommand
from aog.commands.use_ability_command import UseAbilityCommand
from aog.ecs.echo_turn import NOBODY, EchoMove, EchoTurn
from aog.ecs.state_copier import StateCopier
from aog.ecs.world import World
from aog.systems.crafts.brew_rules import BOMB_KEY

LEAVING_TAGS = frozenset({"stairs", "descend"})


class EchoRecorder:
    @classmethod
    def record(cls, command: BaseCommand, before: World, after: World) -> EchoTurn:
        """Describe the turn that led from the world `before` to the world `after`."""
        move, tile, key = cls._describe(command, before)
        return EchoTurn(
            move=move,
            actor=StateCopier.copy(before.player),
            cost=after.time - before.time,
            tile=tile,
            key=key,
            cooldowns=dict(before.cooldowns),
            counters=dict(before.floor_counters),
            source=command.source if isinstance(command, UseAbilityCommand) else None,
            target=cls._aimed_at(before, tile),
            slain=cls._slain(before, after),
            health=after.hero.health.hp,
            pain=max(0, before.hero.health.hp - after.hero.health.hp),
            end=after.hero.position.point,
            seen=cls._seen(before, after),
        )

    @staticmethod
    def _aimed_at(before: World, tile: tuple[int, int]) -> int:
        foe = before.blocker_at(*tile)
        return foe.eid if foe is not None and not foe.is_player else NOBODY

    @staticmethod
    def _slain(before: World, after: World) -> tuple[int, ...]:
        """The enemies that died in this turn."""
        if before.floor != after.floor:
            return ()
        left = {monster.eid for monster in after.monsters()}
        return tuple(m.eid for m in before.monsters() if m.eid not in left)

    @staticmethod
    def _seen(before: World, after: World) -> tuple[int, ...]:
        """The enemies that were in sight before or after this turn."""
        if before.floor != after.floor:
            return ()
        found = {m.eid for world in (before, after) for m in world.monsters() if world.spotted(m)}
        return tuple(sorted(found))

    @staticmethod
    def playable(turns: tuple[EchoTurn, ...]) -> tuple[EchoTurn, ...]:
        """The turns up to the first use of stairs."""
        return tuple(takewhile(lambda turn: turn.move is not EchoMove.LEAVE, turns))

    @staticmethod
    def _describe(command: BaseCommand, before: World) -> tuple[EchoMove, tuple[int, int], str]:
        tag, *values = command.to_record()
        here = before.player.position.point
        if tag == "move":
            tile = (here[0] + int(values[0]), here[1] + int(values[1]))
            struck = before.blocker_at(*tile) is not None
            return (EchoMove.STRIKE if struck else EchoMove.STEP), tile, ""
        if tag == "throw_brew":
            return EchoMove.ABILITY, (int(values[1]), int(values[2])), BOMB_KEY
        if tag == "ability":
            aimed = (int(values[1]), int(values[2])) if len(values) >= 3 else here
            return EchoMove.ABILITY, aimed, str(values[0])
        if tag == "cast":
            return EchoMove.SPELL, (int(values[1]), int(values[2])), str(values[0])
        if tag == "fire":
            return EchoMove.SHOT, (int(values[0]), int(values[1])), ""
        return (EchoMove.LEAVE if tag in LEAVING_TAGS else EchoMove.REST), here, ""

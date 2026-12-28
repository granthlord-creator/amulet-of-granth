"""
Classes or Structs:
    Checkpoint: Frozen place in a run's journal together with the world as it was there.

Purpose:
    This module describes a spot from which a long run can be continued.
    Loading a save starts here and replays only the turns after it, not the whole run.
    The spot lies as far back as a rewind can reach, so no snapshot is missing after loading.

Description:
    Checkpoint is a frozen dataclass built by the Timeline and written by the WorldCodec.
    The position counts the journal entries that lie before the snapshot.
    The recording holds the rewound turns that still waited to become an Echo at that moment.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.ecs.echo_turn import EchoTurn
from aog.ecs.world import World


@dataclass(frozen=True, slots=True)
class Checkpoint:
    position: int
    world: World
    recording: tuple[EchoTurn, ...] = ()

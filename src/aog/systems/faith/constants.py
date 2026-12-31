"""
Classes or Structs:
    None

Purpose:
    This module keeps every number of the faith rules in one place.
    All gods share these numbers, so one change retunes the pace of all of them.
    Deed keys are named here once, so rules and data can't drift apart.

Description:
    Tiers map to the Favour they are worth and how often they count on each floor.
    A limit of zero means that there is none.
    The names of the deeds match those in gods json.
"""

from __future__ import annotations

MAX_FAVOUR = 100
JOIN_FAVOUR = 10
PASSIVE_FAVOUR = 10

LIKE, LOVE, DISLIKE, HATE = "like", "love", "dislike", "hate"
FAVOUR: dict[str, int] = {LIKE: 1, LOVE: 3, DISLIKE: -2, HATE: -10}
PER_FLOOR: dict[str, int] = {LIKE: 4, LOVE: 1, DISLIKE: 2, HATE: 0}

CROWDED_KILL = "crowded_kill"
CHAMPION_BEATEN = "champion_beaten"
CROWD_BEATEN = "crowd_beaten"
UNNOTICED_KILL = "unnoticed_kill"
SLEEPER_SPARED = "sleeper_spared"
UNSEEN_FLOOR = "unseen_floor"
LOUD_NOISE = "loud_noise"
FLEE = "flee"
DEEDS = frozenset(
    {
        CROWDED_KILL,
        CHAMPION_BEATEN,
        CROWD_BEATEN,
        UNNOTICED_KILL,
        SLEEPER_SPARED,
        UNSEEN_FLOOR,
        LOUD_NOISE,
        FLEE,
    }
)

CROWDED = 2
CROWD = 4
NOTICED_SHARE = 3
FIGHT_OVER_TURNS = 3
SHOWMAN_MAX_PCT = 15

DUEL = "duel"
DUEL_TURNS = 5
DUEL_RANGE = 8
SILENCE = "silence"
SILENCE_TURNS = 5
SILENCE_RANGE = 8
SILENCE_RADIUS = 2
NOISE_SCROLL = "scroll_noise"

"""
Classes or Structs:
    FactText: Puts turns, tiles and areas into words.

Purpose:
    This module keeps the wording of durations and distances the same everywhere.
    One turn is a turn and two are turns, and nobody should have to think of it twice.
    Bosses that shrug an effect off sooner are named in the same place too.

Description:
    FactText offers static methods that return short texts without a full stop.
    The duration and guard methods return whole facts, because many skills share them.
    An area is given as its full width, so a radius of one reads as 3x3.
"""

from __future__ import annotations

from aog.systems.facts.fact import HARM, HELP, Fact


class FactText:
    @staticmethod
    def turns(count: int) -> str:
        return f"{count} turn{'s' if count != 1 else ''}"

    @staticmethod
    def tiles(count: int) -> str:
        return f"{count} tile{'s' if count != 1 else ''}"

    @staticmethod
    def square(radius: int) -> str:
        return f"{2 * radius + 1}x{2 * radius + 1}"

    @classmethod
    def duration(cls, turns: int, boss: int = 0, who: str = "bosses") -> Fact:
        """How long something lasts, and how long on those that shake it off sooner."""
        less = f" ({who}: {boss})" if boss else ""
        return Fact("Duration", cls.turns(turns) + less)

    @classmethod
    def lingering(cls, label: str, power: int, turns: int) -> Fact:
        """Damage that comes back every turn."""
        return Fact(label, f"{power} a turn for {cls.turns(turns)}", HARM)

    @staticmethod
    def shield(amount: int) -> Fact:
        return Fact("Shield", f"absorbs {amount}", HELP)

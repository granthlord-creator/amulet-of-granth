"""
Classes or Structs:
    Fact: One labelled number of a skill.

Purpose:
    This module defines how a skill tells the interface what it does in numbers.
    The label and the value stay apart, so every tooltip lines them up in the same way.
    A tone says what kind of number it is without naming a colour.

Description:
    Fact is an immutable value with a label, a value and one of the tones below it.
    HARM is for damage, HELP for healing and shields, and PLAIN for everything else.
    The text property joins label and value for places that show whole lines.
"""

from __future__ import annotations

from dataclasses import dataclass

HARM, HELP, PLAIN = "harm", "help", "plain"


@dataclass(frozen=True, slots=True)
class Fact:
    label: str
    value: str = ""
    tone: str = PLAIN

    @property
    def text(self) -> str:
        return f"{self.label}: {self.value}".rstrip()

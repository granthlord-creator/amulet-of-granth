"""
Classes or Structs:
    LegendNamer: Makes up a name for a legendary item from random sounds.

Purpose:
    This module gives every legendary item a name nobody has read before.
    There is no list of names, because players would soon know it by heart.
    With many millions of possible names, the same one practically never returns.

Description:
    LegendNamer joins two or three syllables of an opening, a vowel and sometimes an ending.
    A name with a rude sound in it is thrown away and rolled again.
    The random stream comes from the caller, so a replay invents the same names.
"""

from __future__ import annotations

import random

OPENINGS = tuple(
    "b br c cr d dr f g gr h j k kr l m n p pr r s sk st t th tr v vr w z zh x dh gh".split()
)
VOWELS = tuple("a e i o u y ae ei ia ou".split())
ENDINGS = tuple("k l m n r s t x th rn st sh nd rk".split())
RUDE = tuple(
    "fuk fuc shit cunt kunt dik dic cok coc nig nazi rape sex tit ass cum kum pis fag slut "
    "hor wank poo anal anus".split()
)
MIN_PARTS, MAX_PARTS = 2, 3
ENDING_CHANCE = 0.4


class LegendNamer:
    @classmethod
    def name(cls, rng: random.Random) -> str:
        while True:
            parts = rng.randint(MIN_PARTS, MAX_PARTS)
            word = "".join(cls._syllable(rng, last=i == parts - 1) for i in range(parts))
            if not any(rude in word for rude in RUDE):
                return word.capitalize()

    @staticmethod
    def _syllable(rng: random.Random, last: bool) -> str:
        closed = last or rng.random() < ENDING_CHANCE
        ending = rng.choice(ENDINGS) if closed else ""
        return rng.choice(OPENINGS) + rng.choice(VOWELS) + ending

"""
Classes or Structs:
    AppearanceShuffler: Gives every scroll and potion kind a random look for one run.

Purpose:
    This module disguises consumables so each run must rediscover them.
    No two potion kinds share a look, and no two scroll kinds share a seal colour.
    The looks depend only on the seed, so a replayed run looks the same.

Description:
    AppearanceShuffler draws from a private random stream derived from the seed and the word looks.
    Potions sample distinct indexes into the potion look table.
    A scroll's look stores its seal colour in the last digit and a label seed in the rest.
"""

from __future__ import annotations

from aog.concurrency.seeded_rng import derive_rng
from aog.content.content_registry import ContentRegistry


class AppearanceShuffler:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def shuffle(self, seed: int) -> dict[str, int]:
        content = self._content
        rng = derive_rng(seed, "looks")
        scrolls = [k for k in content.consumable_keys if content.items[k].kind == "scroll"]
        potions = [k for k in content.consumable_keys if content.items[k].kind == "potion"]
        potion_looks = rng.sample(range(len(content.appearances.potion_looks)), len(potions))
        colors = len(content.appearances.seal_colors)
        seals = rng.sample(range(colors), len(scrolls))
        scroll_looks = [seal + colors * rng.randrange(1000) for seal in seals]
        appearance = dict(zip(potions, potion_looks))
        appearance.update(zip(scrolls, scroll_looks))
        return appearance

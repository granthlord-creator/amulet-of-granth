"""
Classes or Structs:
    ChampionPromoter: Picks a floor's Champion and gives it its traits.

Purpose:
    This module turns one ordinary monster per floor into a Champion.
    Promoting instead of adding keeps the number of monsters the same.
    Half of the time it leads a pack, which is where some powers become possible.

Description:
    ChampionPromoter is a Factory step that DungeonFactory runs after filling a floor.
    It has its own seeded random stream, so Champions never change the rest of a floor.
    The crown method can also be used directly, which tests and later branches rely on.
"""

from __future__ import annotations

import random

from aog.components.champion_component import ChampionComponent
from aog.content.content_registry import ContentRegistry
from aog.content.monster_template import MonsterTemplate
from aog.ecs.entity import Entity

ARMORED_DEFENSE = 3


class ChampionPromoter:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content
        self._book = content.champions

    def promote(self, groups: list[list[Entity]], floor: int, rng: random.Random) -> Entity | None:
        """Crown one monster of the floor; early floors may stay without a Champion."""
        book = self._book
        if floor < book.first_floor:
            return None
        if floor == book.first_floor and rng.random() >= book.first_chance:
            return None
        allowed = [[m for m in g if m.monster.kind not in book.never] for g in groups]
        packs = [a for a, g in zip(allowed, groups) if a and len(g) > 1]
        singles = [a for a, g in zip(allowed, groups) if a and len(g) == 1]
        lead = bool(packs) and (rng.random() < book.pack_chance or not singles)
        if not (packs if lead else singles):
            return None
        pool = rng.choice(packs) if lead else [m for group in singles for m in group]
        monster, power = self._pick(pool, floor, lead, rng)
        self.crown(monster, floor, power, self._modifiers(monster, floor, lead, power, rng))
        return monster

    def _pick(
        self, pool: list[Entity], floor: int, in_pack: bool, rng: random.Random
    ) -> tuple[Entity, str]:
        """Draw the power first, so archers and casters don't make their few powers common."""
        fitting = {
            trait: [m for m in pool if trait.fits(self._template(m), floor, in_pack)]
            for trait in self._book.powers
        }
        traits = [trait for trait, monsters in fitting.items() if monsters]
        power = rng.choices(traits, [trait.weight for trait in traits])[0]
        return rng.choice(fitting[power]), power.key

    def _modifiers(
        self, monster: Entity, floor: int, in_pack: bool, power: str, rng: random.Random
    ) -> tuple[str, ...]:
        template = self._template(monster)
        keys = [
            t.key
            for t in self._book.modifiers
            if t.fits(template, floor, in_pack) and power not in t.clashes
        ]
        return tuple(rng.sample(keys, min(self._book.modifier_count, len(keys))))

    def _template(self, monster: Entity) -> MonsterTemplate:
        assert monster.monster is not None
        return self._content.monsters[monster.monster.kind]

    def crown(self, monster: Entity, floor: int, power: str, modifiers: tuple[str, ...]) -> None:
        """Give a monster these traits, its new name and its new strength."""
        assert monster.monster is not None
        book = self._book
        champion = ChampionComponent(power, modifiers)
        pct = book.hardy_health_pct if champion.has("hardy") else book.health_pct
        health = round(monster.health.base_max_hp * pct / 100)
        monster.health.hp = monster.health.base_max_hp = health
        if champion.has("brutal"):
            champion.might = book.step(book.brutal_floors, floor)
            monster.combat.base_attack += champion.might
        if champion.has("armored"):
            steps = book.step(book.armored_floors, floor)
            monster.combat.base_defense += ARMORED_DEFENSE * steps
        titles = [book.trait(key).name for key in (*modifiers, power)]
        monster.name = " ".join((*titles, monster.name))
        monster.monster.champion = champion

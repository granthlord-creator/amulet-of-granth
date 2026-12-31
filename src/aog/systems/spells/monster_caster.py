"""
Classes or Structs:
    MonsterCaster: Lets monsters with spells in their stat block cast them at the player.

Purpose:
    This module gives goblin archers, pyromancers, shamans and storm callers their ranged attacks.
    A monster casts when it sees the player within range, its spell is ready and its roll succeeds.
    Its missiles fly over several turns like the player's, so a quick player can dodge them.

Description:
    MonsterCaster reads the spells, range and cast chance from the monster's MonsterTemplate.
    Cooldowns live in the monster's buffs under MONSTER_COOLDOWN_PREFIX, so they tick and rewind.
    The cast chance rolls on the world's seeded random stream only when a spell is ready.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.crafts.constants import DISARMED, WEAPON_SPELLS
from aog.systems.faith.silence_rules import SilenceRules
from aog.systems.spells.constants import MONSTER_COOLDOWN_PREFIX
from aog.systems.spells.data_spell import DataSpell
from aog.systems.spells.spell_targeting import SpellTargeting


class MonsterCaster:
    def __init__(
        self, content: ContentRegistry, spells: dict[str, DataSpell], targeting: SpellTargeting
    ) -> None:
        self._content = content
        self._spells = spells
        self._targeting = targeting

    def try_cast(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        if monster.monster is None:
            return False
        template = self._content.monsters[monster.monster.kind]
        player = world.player
        position = monster.position
        if not template.spells or not player.alive:
            return False
        if not world.is_visible(position.x, position.y):
            return False
        if position.distance_to(player.position) > template.cast_range:
            return False
        known = (self._spells.get(k) for k in template.spells)
        ready = [s for s in known if s is not None and self._ready(world, monster, s)]
        if DISARMED in monster.status.buffs:
            ready = [s for s in ready if s.key not in WEAPON_SPELLS]
        if SilenceRules.muted(world, position.point) and not monster.monster.boss:
            ready = [s for s in ready if s.key in WEAPON_SPELLS]
        if not ready or world.rng.random() * 100 >= template.cast_chance:
            return False
        spell = ready[0]
        spell.cast(world, monster, player.position.point, events)
        rest = spell.template.monster_cooldown or spell.cooldown
        monster.status.buffs[MONSTER_COOLDOWN_PREFIX + spell.key] = rest + 1
        return True

    def _ready(self, world: World, monster: Entity, spell: DataSpell) -> bool:
        if monster.status.buffs.get(MONSTER_COOLDOWN_PREFIX + spell.key, 0) > 0:
            return False
        tile = world.player.position.point
        template = spell.template
        if template.is_projectile:
            return tile in self._targeting.path(world, monster, template, tile)
        if template.shape == "self_area":
            return tile in self._targeting.area(world, monster, template, tile)
        return self._targeting.problem(world, monster, template, tile) is None

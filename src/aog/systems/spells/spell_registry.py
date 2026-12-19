"""
Classes or Structs:
    SpellRegistry: Lookup from spell key to its Strategy, plus the shared casting rules.

Purpose:
    This module lists every spell in the game and decides who may cast what.
    The hotbar, the targeting overlay, the cast command and monster casters all ask it.
    It also registers the projectile payloads and zone effects that spells need.

Description:
    SpellRegistry builds each BaseSpell with its collaborators injected through the constructor.
    It satisfies TargetingProviderProtocol for the overlay and MonsterCasterProtocol for the AI.
    Cooldowns are stored in World.cooldowns under the spell key and tick in StatusSystem.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.combat_system import CombatSystem
from aog.systems.fov_system import FovSystem
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.spells.base_spell import BaseSpell
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.systems.zones.zone_system import ZoneSystem


class SpellRegistry:
    def __init__(
        self,
        content: ContentRegistry,
        combat: CombatSystem,
        stats: StatsSystem,
        fov: FovSystem,
        projectiles: ProjectileSystem,
        zones: ZoneSystem,
        afflictions: AfflictionSystem,
    ) -> None:
        self._content = content
        self._combat = combat
        self._stats = stats
        self._fov = fov
        self._projectiles = projectiles
        self._zones = zones
        self._afflictions = afflictions
        spells: list[BaseSpell] = []
        self._by_key = {s.key: s for s in spells}

    def get(self, key: str) -> BaseSpell | None:
        return self._by_key.get(key)

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._by_key)

    def hotbar_keys(self, player: Entity) -> tuple[str, ...]:
        book = player.spellbook
        if book is None:
            return ()
        return tuple(k for k in book.memorized if k in self._by_key and book.knows(k))

    def unavailable(
        self, world: World, player: Entity, key: str, tile: Point | None = None
    ) -> str | None:
        spell = self.get(key)
        book = player.spellbook
        if spell is None or book is None or not book.knows(key):
            return "Unknown spell"
        if world.cooldowns.get(key, 0) > 0:
            return "Not ready"
        return spell.unavailable(world, player, tile)

    def preview(self, world: World, player: Entity, key: str, tile: Point) -> TargetPreview:
        spell = self.get(key)
        if spell is None:
            return TargetPreview(reason="Unknown spell")
        reason = self.unavailable(world, player, key, tile)
        preview = spell.preview(world, player, tile)
        if reason is not None:
            return TargetPreview(preview.path, preview.area, False, reason, preview.color)
        return preview

    def cast(
        self, world: World, player: Entity, key: str, tile: Point, events: list[BaseEvent]
    ) -> int | None:
        spell = self.get(key)
        if spell is None or self.unavailable(world, player, key, tile) is not None:
            return None
        world.cooldowns[key] = spell.cooldown
        return spell.cast(world, player, tile, events)

    def try_cast(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        """MonsterCasterProtocol: monsters with spells cast them here."""
        return False

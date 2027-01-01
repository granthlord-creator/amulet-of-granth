"""
Classes or Structs:
    SpellRegistry: Lookup from spell key to its Strategy, plus the shared casting rules.

Purpose:
    This module lists every spell in the game and decides who may cast what.
    The hotbar, the targeting overlay, the cast command and monster casters all ask it.
    It also registers the projectile payload and zone effect that spells need.

Description:
    SpellRegistry builds a DataSpell for each SpellTemplate and wires executor, costs and learning.
    It satisfies TargetingProviderProtocol for the overlay and MonsterCasterProtocol for the AI.
    Player cooldowns are stored in World.cooldowns under the spell key and tick in StatusSystem.
"""

from __future__ import annotations

from dataclasses import replace

from aog.systems.faith.relic_pace import RelicPace
from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.content.spell_template import SpellTemplate
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.combat_system import CombatSystem
from aog.systems.elements.absorb_rules import AbsorbRules
from aog.systems.elements.constants import ELEMENTS
from aog.systems.elements.element_forecast import ElementForecast
from aog.systems.elements.element_reactions import ElementReactions
from aog.systems.faith.power_memory import SPELL, PowerMemory
from aog.systems.faith.silence_rules import SilenceRules
from aog.systems.fov_system import FovSystem
from aog.systems.mana.mana_system import ManaSystem
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.spells.base_spell import BaseSpell
from aog.systems.spells.constants import MISSILE_PAYLOAD, ZONE_EFFECT
from aog.systems.spells.data_spell import DataSpell
from aog.systems.spells.effects.spell_effect_registry import SpellEffectRegistry
from aog.systems.spells.monster_caster import MonsterCaster
from aog.systems.spells.spell_costs import SpellCosts
from aog.systems.spells.spell_executor import SpellExecutor
from aog.systems.spells.spell_failure import SpellFailure
from aog.systems.spells.spell_harm import SpellHarm
from aog.systems.spells.spell_learning import SpellLearning
from aog.systems.spells.spell_payload import SpellPayload
from aog.systems.spells.spell_requirements import SpellRequirements
from aog.systems.spells.spell_targeting import SpellTargeting
from aog.systems.spells.spell_zone_effect import SpellZoneEffect
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.systems.zones.zone_system import ZoneSystem
from aog.systems.wound_rules import WoundRules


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
        reactions: ElementReactions,
        mana: ManaSystem | None = None,
    ) -> None:
        self._content = content
        self._stats = stats
        self._reactions = reactions
        self.mana = mana or ManaSystem(stats)
        harm = SpellHarm(combat, afflictions, stats, fov)
        executor = SpellExecutor(
            SpellEffectRegistry(harm, self.mana, zones), reactions, AbsorbRules(self.mana)
        )
        targeting = SpellTargeting()
        self.costs = SpellCosts(stats, self.mana)
        self.requirements = SpellRequirements(content)
        self.failure = SpellFailure(content, stats)
        self.learning = SpellLearning(content, stats.modifiers)
        self._by_key = {
            key: DataSpell(t, targeting, executor, harm, projectiles)
            for key, t in content.spells.items()
        }
        self._monsters = MonsterCaster(content, self._by_key, targeting)
        if MISSILE_PAYLOAD not in projectiles.payloads.keys:
            projectiles.payloads.register(SpellPayload(content, executor, targeting))
        if ZONE_EFFECT not in zones.effects.keys:
            zones.effects.register(SpellZoneEffect(content, executor, stats))

    def get(self, key: str) -> BaseSpell | None:
        return self._by_key.get(key)

    def template(self, key: str) -> SpellTemplate | None:
        return self._content.spells.get(key)

    @property
    def keys(self) -> tuple[str, ...]:
        """Every spell a player can learn, in spells json order."""
        shared = ((k, s.template) for k, s in self._by_key.items())
        return tuple(k for k, t in shared if not t.monster_only)

    def hotbar_keys(self, player: Entity) -> tuple[str, ...]:
        book = player.spellbook
        if book is None:
            return ()
        return tuple(k for k in book.memorized if k in self._by_key and book.knows(k))

    def cost_label(self, player: Entity, key: str) -> str:
        template = self.template(key)
        return self.costs.label(player, template) if template is not None else ""

    def unavailable(
        self, world: World, player: Entity, key: str, tile: Point | None = None
    ) -> str | None:
        spell = self._by_key.get(key)
        book = player.spellbook
        if spell is None or book is None or not book.knows(key):
            return "Unknown spell"
        if world.cooldowns.get(key, 0) > 0:
            return "Not ready"
        if SilenceRules.muted(world, player.position.point):
            return "Not in the Silence"
        problem = self.costs.problem(player, spell.template)
        problem = problem or self.requirements.unmet(player, spell.template)
        return problem or spell.unavailable(world, player, tile)

    def preview(self, world: World, player: Entity, key: str, tile: Point) -> TargetPreview:
        spell = self.get(key)
        if spell is None:
            return TargetPreview(reason="Unknown spell")
        reason = self.unavailable(world, player, key, tile)
        preview = spell.preview(world, player, tile)
        if reason is not None:
            return TargetPreview(preview.path, preview.area, False, reason, preview.color)
        element = next((s for s in spell.schools if s in ELEMENTS), "")
        if not element or not self._reactions.gifted(player):
            return preview
        return replace(preview, note=ElementForecast.of(world.blocker_at(*tile), element))

    def cast(
        self, world: World, player: Entity, key: str, tile: Point, events: list[BaseEvent]
    ) -> int | None:
        spell = self._by_key.get(key)
        if spell is None or self.unavailable(world, player, key, tile) is not None:
            return None
        PowerMemory.note(world, key)
        world.cooldowns[key] = self._pace(player, key, spell.cooldown)
        careful = self._stats.modifiers.of(player).has(mk.THOUGHTFUL)
        if not careful:
            self._pay(world, player, spell.template)
        if self.failure.fizzles(world, player, spell.template, events):
            world.cooldowns[key] = 0
            return self._stats.move_time(player)
        if careful:
            self._pay(world, player, spell.template)
        PowerMemory.remember(world, SPELL, key, tile)
        return spell.cast(world, player, tile, events)

    def _pace(self, player: Entity, key: str, turns: int) -> int:
        """The waiting time of a spell, shorter for a New Idea."""
        mods = self._stats.modifiers.of(player)
        if mods.has(mk.NEW_IDEA) and turns:
            turns = PowerMemory.pace(player, key, turns)
        return RelicPace.wait(player, mods, turns) if turns else turns

    def release(
        self,
        world: World,
        caster: Entity,
        key: str,
        blessed: Entity,
        events: list[BaseEvent],
        strength: int = 100,
        mark: str = "",
    ) -> bool:
        """Cast a spell nobody learned or pays for; False when it finds nobody to hit."""
        spell = self._by_key[key]
        tile = spell.best_tile(world, caster)
        if tile is None:
            world.log(f"Your Echo's {spell.display_name} finds nobody.", heard=True)
            return False
        world.log(f"Your Echo casts {spell.display_name}!", heard=True)
        spell.release(world, caster, tile, events, blessed, strength, mark)
        return True

    def _pay(self, world: World, player: Entity, template: SpellTemplate) -> None:
        blood = self.costs.pay(player, template)
        if blood:
            WoundRules.note(world, player, blood, player, template.name, "blood")
            world.log(f"You pay {blood} blood.")

    def try_cast(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        """MonsterCasterProtocol: monsters with spells cast them here."""
        return self._monsters.try_cast(world, monster, events)

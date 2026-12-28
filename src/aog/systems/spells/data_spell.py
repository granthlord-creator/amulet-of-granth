"""
Classes or Structs:
    DataSpell: A spell whose behaviour is fully described by a SpellTemplate from spells json.

Purpose:
    This module turns one data record into a castable spell for players and monsters alike.
    Instant spells strike their victims at once, ignoring anything standing in between.
    Projectile spells launch a missile that flies over several turns and can be dodged.

Description:
    DataSpell implements the BaseSpell Strategy and delegates aiming to SpellTargeting.
    Instant results run through the SpellExecutor, while missiles go to ProjectileSystem.
    Missiles carry the spell key and the caster's spell scale so the hit resolves later unchanged.
"""

from __future__ import annotations

from aog.content.spell_template import SpellTemplate
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.spell_released_event import SpellReleasedEvent
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.spells.base_spell import BaseSpell
from aog.systems.spells.constants import MISSILE_PAYLOAD
from aog.systems.spells.spell_aim import SpellAim
from aog.systems.spells.spell_executor import SpellExecutor
from aog.systems.spells.spell_harm import SpellHarm
from aog.systems.spells.spell_targeting import SpellTargeting
from aog.systems.targeting.target_preview import TargetPreview


class DataSpell(BaseSpell):
    def __init__(
        self,
        template: SpellTemplate,
        targeting: SpellTargeting,
        executor: SpellExecutor,
        harm: SpellHarm,
        projectiles: ProjectileSystem,
    ) -> None:
        self.template = template
        self.key = template.key
        self.display_name = template.name
        self.description = f"{template.name}: {template.desc}"
        self.schools = template.schools
        self.cooldown = template.cooldown
        self.max_range = template.range
        self.glyph = template.glyph
        self.icon_color = template.color
        self._targeting = targeting
        self._executor = executor
        self._harm = harm
        self._projectiles = projectiles

    def unavailable(self, world: World, caster: Entity, tile: Point | None) -> str | None:
        if tile is None:
            return None
        return self._targeting.problem(world, caster, self.template, tile)

    def preview(self, world: World, caster: Entity, tile: Point) -> TargetPreview:
        return self._targeting.preview(world, caster, self.template, tile)

    def cast(self, world: World, caster: Entity, tile: Point, events: list[BaseEvent]) -> int:
        self._announce(world, caster)
        self.release(world, caster, tile, events)
        return self._harm.stats.move_time(caster)

    def best_tile(self, world: World, caster: Entity) -> Point | None:
        return SpellAim.best(world, caster, self.template, self._targeting)

    def release(
        self,
        world: World,
        caster: Entity,
        tile: Point,
        events: list[BaseEvent],
        blessed: Entity | None = None,
        strength: int = 100,
        mark: str = "",
    ) -> None:
        """Let the spell happen; its shields may go to somebody else, and it may leave marks."""
        t = self.template
        origin = self._targeting.origin(world, caster, t, tile)
        if t.is_self_cast:
            tile = origin
        scale = self._harm.scale(caster) * self._harm.taste(caster, self.template) // 100
        scale = scale * strength // 100
        area = self._targeting.area(world, caster, t, tile)
        ctx = self._executor.context(world, caster, t, scale, tile, events, area, origin)
        if t.is_projectile:
            self._projectiles.launch(
                world,
                caster,
                MISSILE_PAYLOAD,
                self._targeting.path(world, caster, t, tile),
                t.speed,
                events,
                power=scale,
                pierce=t.pierce,
                color=t.color,
                style=t.style,
                data={"spell": t.key, "mark": mark} if mark else {"spell": t.key},
                origin=origin,
            )
        else:
            events.append(SpellReleasedEvent(caster.eid, t.key, tile, area, origin))
            for victim in self._targeting.victims(world, caster, t, tile):
                if victim.alive and victim.eid not in ctx.hits:
                    self._executor.strike(ctx, victim)
            self._executor.on_ground(ctx)
            if mark:
                self._executor.leave_marks(ctx, mark)
        ctx.caster = blessed or caster
        self._executor.on_self(ctx)

    def _announce(self, world: World, caster: Entity) -> None:
        if caster.is_player:
            world.log(f"You cast {self.display_name}.")
        else:
            world.log(f"The {caster.name} casts {self.display_name}!")

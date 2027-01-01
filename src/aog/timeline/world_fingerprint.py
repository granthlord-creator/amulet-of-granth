"""
Classes or Structs:
    WorldFingerprint: Builds a compact comparable summary of a world.

Purpose:
    This module lets tests prove that two worlds are identical.
    Replays, rewinds and peeks must match the real game down to the random stream state.
    Comparing a tuple is far easier than comparing nested objects.

Description:
    WorldFingerprint turns every changing field of the world into nested tuples.
    Entities, the Echo, projectiles, zones, items, cooldowns and floors are included.
    Maps are excluded because they never change after generation.
"""

from __future__ import annotations

from dataclasses import astuple, fields

from aog.components.champion_component import ChampionComponent
from aog.components.court_component import CourtComponent
from aog.ecs.entity import Entity
from aog.ecs.world import World


class WorldFingerprint:
    @staticmethod
    def of(world: World) -> tuple:
        floors = tuple(
            (
                number,
                tuple((m.position.point, m.health.hp, m.alive) for m in state.monsters),
                tuple(sorted(state.items.items())),
                tuple(sorted(state.coffins.items())),
                tuple(sorted((s, shop.goods) for s, shop in state.shops.items())),
                tuple(sorted(state.gold.items())),
            )
            for number, state in sorted(world.floors.items())
            if number != world.floor
        )
        return (
            world.time,
            world.floor,
            world.stat_points,
            tuple(world.item_offers),
            world.rng.getstate(),
            tuple(WorldFingerprint._entity(e) for e in world.entities),
            tuple(sorted(world.floor_items.items())),
            tuple(sorted(world.cooldowns.items())),
            floors,
            tuple(sorted(world.identification.known)),
            tuple(sorted(world.fog.items())),
            tuple(
                (p.pid, p.index, p.budget, p.held, p.payload_key, p.path) for p in world.projectiles
            ),
            tuple(
                (z.zid, z.effect_key, z.tiles, z.turns_left, z.power, tuple(z.data.items()))
                for z in world.zones
            ),
            tuple(sorted(world.braziers)),
            tuple(sorted(world.coffins.items())),
            (tuple(sorted(world.altars.items())), WorldFingerprint._faith(world.hero)),
            tuple(sorted(world.portals.items())),
            tuple(sorted(world.left_behind)),
            (world.gold, tuple(sorted(world.gold_piles.items()))),
            tuple(sorted((spot, shop.goods) for spot, shop in world.shops.items())),
            tuple(world.wounds.wounds),
            tuple(sorted(world.wounds.carriers.items())),
            (world.echo_aim, WorldFingerprint._echo(world)),
        )

    @staticmethod
    def _faith(hero: Entity) -> tuple:
        faith = hero.faith
        if faith is None:
            return ()
        values = (getattr(faith, field.name) for field in fields(faith))
        return tuple(WorldFingerprint._steady(value) for value in values)

    @staticmethod
    def _steady(value: object) -> object:
        """The same value in an order that never changes."""
        if isinstance(value, dict):
            return tuple(sorted(value.items()))
        if isinstance(value, set):
            return tuple(sorted(value))
        return tuple(value) if isinstance(value, list) else value

    @staticmethod
    def _echo(world: World) -> tuple:
        echo = world.echo
        if echo is None:
            return ()
        return (
            (len(echo.turns), echo.next_turn, echo.wait, echo.kind, echo.started, echo.left),
            (echo.aim, tuple(echo.foes), tuple(echo.hitters), tuple(echo.recipe), echo.brew),
            (echo.spent, echo.over, echo.encore, echo.body.echo_pct, echo.span),
            WorldFingerprint._entity(echo.body),
        )

    @staticmethod
    def _brain(e: Entity) -> tuple:
        if e.monster is None:
            return ()
        brain, pastime = e.monster.brain, e.monster.pastime
        return (
            brain.backed_off,
            brain.retreats,
            brain.pressed,
            brain.fled,
            brain.flee_turns,
            brain.called,
            brain.calling_since,
            brain.drumming,
            brain.ringing,
            brain.facing,
            brain.flanked,
            brain.provoked,
            brain.enraged,
            brain.flutter,
            brain.last_health,
            brain.fallen_kind,
            (brain.twin, brain.meals, e.monster.fallen),
            e.monster.kind,
            (e.monster.carried, e.monster.purse),
            e.monster.remains,
            e.monster.raised,
            e.monster.summoned,
            WorldFingerprint._court(e.monster.court),
            WorldFingerprint._champion(e.monster.champion),
            pastime.kind,
            pastime.facing,
            pastime.step,
            pastime.heading,
            pastime.waits,
            pastime.partner,
            pastime.script,
            pastime.line,
            pastime.quiet,
        )

    @staticmethod
    def _court(court: CourtComponent | None) -> tuple:
        if court is None:
            return ()
        return (
            court.seated,
            tuple(sorted(court.coffins.items())),
            court.shielded,
            court.waves,
            court.paid,
            court.until_spawn,
            tuple(court.crawlers),
        )

    @staticmethod
    def _champion(champion: ChampionComponent | None) -> tuple:
        if champion is None:
            return ()
        return (
            champion.power,
            champion.modifiers,
            champion.pace,
            champion.leech,
            champion.sand,
            champion.past,
            champion.returned,
        )

    @staticmethod
    def _entity(e: Entity) -> tuple:
        status = e.status
        player = ()
        book = e.spellbook
        spells = (tuple(book.known), tuple(book.memorized)) if book is not None else ()
        mana = (e.mana.current, e.mana.maximum, e.mana.progress) if e.mana is not None else ()
        if e.progression is not None and e.equipment is not None and e.inventory is not None:
            player = (
                e.progression.level,
                e.progression.xp,
                tuple(sorted(e.progression.stats.items())),
                tuple(e.progression.talents),
                tuple(sorted(e.equipment.slots.items())),
                tuple(e.inventory.cells),
                tuple(sorted(e.equipment.spare.items())),
                astuple(e.craft) if e.craft is not None else (),
            )
        return (
            e.position.point,
            e.health.hp,
            e.health.gate,
            e.alive,
            e.awareness.aware,
            e.energy.energy,
            status.poison,
            status.poison_turns,
            status.bleed,
            status.bleed_turns,
            status.ward,
            status.ward_turns,
            e.health.leech,
            (e.awareness.last_seen, e.awareness.blind_goal),
            e.awareness.suspicion,
            e.awareness.lost_turns,
            status.poison_trail,
            (status.spiked, status.keen_venom, status.jumped_venom, e.awareness.wary),
            (e.awareness.met, e.awareness.seen_asleep, e.awareness.ambushed),
            WorldFingerprint._brain(e),
            tuple(sorted(status.buffs.items())),
            (tuple(sorted(status.stamps.items())), status.last_spell),
            tuple(sorted((k, tuple(v)) for k, v in status.dots.items())),
            spells,
            mana,
            player,
        )

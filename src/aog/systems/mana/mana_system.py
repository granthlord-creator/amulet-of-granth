"""
Classes or Structs:
    ManaSystem: Reads, spends, restores and regenerates the player's mana.

Purpose:
    This module holds the rules of the mana pool that pays for spells.
    Clever characters have deeper pools and recover faster, so mages can cast more often.
    The hotbar, the HUD and the spell registry all ask it how much mana is left.

Description:
    ManaSystem takes the maximum from StatsSystem.max_mana and syncs the stored component to it.
    Reading is pure, while spending, restoring and the per-turn tick sync the component first.
    Regeneration adds progress every turn and turns each full hundred into one point of mana.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.constants import MANA_REGEN_BASE, MANA_REGEN_PER_INT, MANA_REGEN_PER_LEVEL
from aog.systems.stats_system import StatsSystem

PROGRESS_PER_POINT = 100


class ManaSystem:
    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def max_mana(self, player: Entity) -> int:
        return self._stats.max_mana(player) if player.mana is not None else 0

    def current(self, player: Entity) -> int:
        """Current mana as the rules see it, without changing the component."""
        mana = player.mana
        if mana is None:
            return 0
        top = self.max_mana(player)
        return max(0, min(top, mana.current + top - mana.maximum))

    def regen_per_turn(self, player: Entity) -> int:
        """Regeneration progress gained per turn, in hundredths of a mana point."""
        if player.progression is None:
            return 0
        intelligence = self._stats.derive(player).intelligence
        level = player.progression.level
        return MANA_REGEN_BASE + MANA_REGEN_PER_INT * intelligence + MANA_REGEN_PER_LEVEL * level

    def sync(self, player: Entity) -> None:
        mana = player.mana
        if mana is not None:
            mana.current, mana.maximum = self.current(player), self.max_mana(player)

    def spend(self, player: Entity, amount: int) -> None:
        if player.mana is not None and amount > 0:
            self.sync(player)
            player.mana.current = max(0, player.mana.current - amount)

    def restore(self, player: Entity, amount: int) -> int:
        """Give back mana and return how much was actually restored."""
        mana = player.mana
        if mana is None or amount <= 0:
            return 0
        self.sync(player)
        restored = min(amount, mana.maximum - mana.current)
        mana.current += restored
        return restored

    def tick(self, world: World) -> None:
        player = world.player
        mana = player.mana
        if mana is None or not player.alive:
            return
        self.sync(player)
        if mana.current >= mana.maximum:
            mana.progress = 0
            return
        mana.progress += self.regen_per_turn(player)
        points, mana.progress = divmod(mana.progress, PROGRESS_PER_POINT)
        self.restore(player, points)

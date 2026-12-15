"""
Classes or Structs:
    None

Purpose:
    This module tests the Object Pool that recycles particles.
    Burned out particles must return to the pool instead of being thrown away.
    Spawning after that must reuse the same objects.

Description:
    Tests spawn short-lived particles and step the pool past their lifetime.
    Object identity shows whether a particle was reused.
    No window is needed because particles are plain data.
"""

from __future__ import annotations

from aog.effects.particle_pool import ParticlePool


def test_particles_are_recycled():
    pool = ParticlePool(size=2)
    pool.spawn(0, 0, 1, 1, 0.1, (255, 0, 0), 3, 0.0)
    first = pool.active[0]
    pool.update(0.2)
    assert pool.active == []
    pool.spawn(5, 5, 0, 0, 1.0, (0, 255, 0), 2, 0.0)
    assert pool.active[0] is first and pool.active[0].x == 5

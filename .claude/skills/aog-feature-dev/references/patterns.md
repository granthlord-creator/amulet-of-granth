# Design Pattern Sketches for Amulet of Granth

Short, project-specific shapes for the patterns listed in SKILL.md. Adapt names
to what already exists in `src/aog/`; these are starting points, not code to
paste blindly.

## Contents
1. Command — actions and rewind
2. Memento + Timeline — rewind & peek the future
3. State — game screens
4. Observer — EventBus
5. Factory / Prototype — data-driven entities
6. Strategy — AI, generators, formulas
7. ECS — components and systems
8. Flyweight, Object Pool, Dependency Injection

---

## 1. Command — actions and rewind

Every change to game state that a turn can make is a command. This is what
makes rewind possible: the timeline stores executed commands and can undo them.

```python
# commands/base_command.py
class BaseCommand(ABC):
    @abstractmethod
    def execute(self, world: World) -> CommandResult: ...
    @abstractmethod
    def undo(self, world: World) -> None: ...
```

Concrete commands: `MoveCommand`, `MeleeAttackCommand`, `PickUpItemCommand`,
`WaitCommand`. Input handlers and AI produce commands; they never mutate the
world directly.

## 2. Memento + Timeline — rewind & peek the future

- `WorldMemento` (frozen dataclass) — a snapshot of the minimal state needed to
  restore a turn (component arrays as numpy copies, RNG state).
- `TimelineHistory` — ring buffer of `(turn, memento, commands)`, bounded by
  `MAX_REWIND_TURNS`.
- `FutureSimulator` — clones a memento, replays N turns with AI strategies on a
  worker thread, and returns a read-only `FuturePreview`. It never touches the
  live world.

Snapshots every K turns + command undo in between keeps memory low.

## 3. State — game screens

```python
class BaseGameState(ABC):
    def on_enter(self) -> None: ...
    def on_exit(self) -> None: ...
    @abstractmethod
    def handle_input(self, event: InputEvent) -> BaseGameState | None: ...
    @abstractmethod
    def update(self, dt: float) -> None: ...
    @abstractmethod
    def render(self, renderer: RendererProtocol) -> None: ...
```

`GameStateMachine` holds a stack (push for overlays like inventory/targeting,
pop to return). States: `MainMenuState`, `PlayingState`, `InventoryState`,
`TargetingState`, `RewindState`, `GameOverState`.

## 4. Observer — EventBus

```python
class EventBus:
    def subscribe(self, event_type: type[E], handler: Callable[[E], None]) -> Subscription: ...
    def publish(self, event: BaseEvent) -> None: ...      # main thread only
    def publish_threadsafe(self, event: BaseEvent) -> None: ...  # queues for main thread
```

Events are frozen dataclasses named in past tense: `EntityMovedEvent`,
`EntityDiedEvent`, `ItemPickedUpEvent`, `TurnEndedEvent`, `TimeRewoundEvent`.
UI message log, sound and statistics subscribe; combat code doesn't know they
exist.

## 5. Factory / Prototype — data-driven entities

- `data/monsters.json` describes monsters; `MonsterFactory.create("goblin", pos)`
  builds the entity with its components.
- Prototype: the factory keeps a fully-built template per id and deep-copies it,
  so loading/parsing happens once.
- Abstract Factory when a biome changes a whole family: `CryptBiomeFactory`
  vs `ForestBiomeFactory` producing matching tiles, monsters and loot.

## 6. Strategy — AI, generators, formulas

- AI: `BaseAiStrategy.decide(entity, world) -> BaseCommand` with
  `MeleeChaserAi`, `FleeingAi`, `RangedKiterAi`, `WandererAi`.
- Dungeon generation: `BaseMapGenerator.generate(seed, size) -> GameMap` with
  `BspRoomsGenerator`, `CellularCaveGenerator`. Generators are pure and seeded,
  so they are safe to run on workers.
- Combat: `BaseDamageStrategy` for formulas, swappable per difficulty.

## 7. ECS — components and systems

- Components: `@dataclass(slots=True)` data only — `PositionComponent`,
  `HealthComponent`, `RenderableComponent`, `AiComponent`, `InventoryComponent`.
- Systems: one class per concern, `update(world)` iterates the entities with
  the components it needs — `MovementSystem`, `FovSystem`, `CombatSystem`,
  `TurnSystem`.
- Where it pays off, store hot components as numpy arrays (structure of arrays)
  so systems vectorize and snapshot cheaply.

## 8. Flyweight, Object Pool, Dependency Injection

- Flyweight: `TileType` (glyph, colors, walkable, transparent) defined once in a
  `TileRegistry`; the map stores only small integer ids in a numpy array.
- Object Pool: `ParticlePool`, `ProjectilePool` reuse instances for short-lived
  visual effects.
- Dependency Injection: `app/` builds services (`EventBus`, `TaskRunner`,
  `Renderer`, factories) once and passes them into constructors. No module-level
  singletons or global mutable state.

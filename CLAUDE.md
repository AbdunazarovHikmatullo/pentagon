# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Run the game
python main.py

# Install dependencies (uses a .venv already present)
pip install -r requirements.txt
```

There are no tests or linting configurations in this project.

## Architecture

Pentagon is a real-time strategy game built with pygame. The entry point is `main.py`, which creates a `GameApp` that runs the main loop at 60 FPS in fullscreen.

### Layer structure

```
GameApp          – pygame init, main loop, ESC/quit handling
  └── SandboxScene  – camera, zoom, minimap, HUD, input routing
        └── GameWorld – all simulation state and systems
```

**`game/app.py`** — thin loop: tick, dispatch events to scene, call `scene.update(dt)` and `scene.render(screen)`.

**`game/scenes/sandbox.py` (`SandboxScene`)** — owns the camera (`camera_position`, `zoom`), translates between screen and world coordinates via `_screen_to_world`, handles all mouse/keyboard events, draws the minimap, HUD buttons, selection box, and unit path overlays. All world interaction goes through `self.world`.

**`game/world.py` (`GameWorld`)** — owns all simulation objects and wires them together. Holds `empires`, `kingdoms`, `unit_manager`, and one instance of each system. Its `update(dt)` calls every system in order: economy → enemy recruitment → friendly AI → enemy AI → units → formation → combat → capture.

### Core data types

- **`Microbot`** (`game/entities/microbot.py`) — the only unit type. Holds position, health, speed, attack state, `ai_mode` (`"manual"` / `"defense"` / `"attack"`), `behavior_mode` (`"attack"` / `"defend"`), `home_position`, and `target_position`. Moves toward `target_position` each tick, renders itself with a health bar and directional eyes.

- **`Kingdom`** (`game/kingdom.py`) — a territory node. Generates income each tick via `budget_per_second` (base + captured-kingdom bonus + economic-base bonus). Tracks `capture_progress` and `capture_target_empire_id` for the capture mechanic.

- **`CurrencyWallet`** / **`UnitCost`** (`game/currency.py`) — four-tier currency: diamond > gold > silver > copper (1000:100:10:1). All arithmetic is done in copper units and then re-denominated.

- **`UnitArchetype`** (`game/unit_types.py`) — frozen stats + cost for the four unit types: `worker`, `soldier`, `guardian`, `raider`.

### Systems (`game/systems/`)

| System | Responsibility |
|---|---|
| `SelectionSystem` | LMB click/drag-select, move/attack commands, behavior mode changes |
| `FriendlyAISystem` | Auto-moves player units in `"defend"` or `"attack"` mode toward enemy kingdom |
| `EnemyAISystem` | Drives enemy units toward player kingdom |
| `CombatSystem` | Each unit attacks closest in-range enemy; removes dead units |
| `FormationSystem` | Spreads units so they don't stack on the same target |
| `KingdomCaptureSystem` | Accumulates capture progress when only one empire has units near a kingdom |
| `EconomySystem` | Calls `kingdom.update(dt)` to tick income |
| `RecruitmentSystem` | Spawns units for player (manual) and enemy (auto) when they can afford it |

### Settings

All tunable constants live in `game/settings.py` (`DisplaySettings` frozen dataclass): world size, zoom limits, colors, kingdom income rate, starting budget, capture duration, and AI radii.

### Coordinate system

World coordinates are absolute pixel positions within the 10 000×10 000 world. The camera maps world → screen via:
```python
screen_pos = (world_pos - camera_position) * zoom
world_pos  = screen_pos / zoom + camera_position
```

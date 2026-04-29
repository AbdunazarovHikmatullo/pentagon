# Pentagon Project Overview

Pentagon is a real-time strategy (RTS) sandbox game built with Python and Pygame. It features a modular architecture where game state is managed by a central world object and specialized systems.

## Core Technologies
- **Language:** Python 3.x
- **Library:** Pygame 2.6.1
- **Architecture:** Scene-based application with a decoupled system-based world logic.

## Project Structure
- `main.py`: Application entry point.
- `game/`:
    - `app.py`: Main game loop and Pygame lifecycle management.
    - `world.py`: Orchestrates game state, empires, kingdoms, and systems.
    - `unit_manager.py`: Manages unit lifecycles, selection, and group commands.
    - `unit_types.py`: Definitions for unit archetypes (Worker, Soldier, Guardian, Raider).
    - `entities/`: Contains game entities like `Microbot`.
    - `systems/`: Domain-specific logic (AI, Combat, Economy, Capture, Formation).
    - `scenes/`: UI and rendering layers (e.g., `SandboxScene`).
    - `settings.py`: Centralized configuration using dataclasses.

## Key Features
- **Kingdom Management:** Kingdoms generate income and can be captured by units.
- **Unit Behaviors:** Units have different archetypes and AI modes (Manual, Defense, Attack).
- **Economy:** Multi-currency system (Copper, Silver, Gold) used for recruitment.
- **Combat:** Real-time combat system with health, damage, and cooldowns.
- **Camera:** Zoomable and pannable camera focused on units or free-roaming.

## Building and Running

### Prerequisites
- Python 3.8+
- Pygame

### Installation
```bash
pip install -r requirements.txt
```

### Running the Game
```bash
python main.py
```

### Controls
- **LMB:** Select unit / Drag select / Click UI buttons.
- **RMB:** Clear selection / Move selected units / Attack targeted unit.
- **MMB Drag:** Pan camera.
- **Mouse Wheel:** Zoom in/out.
- **A:** Set selected units to Attack mode.
- **D:** Set selected units to Defend mode.
- **ESC:** Exit game.

## Development Conventions

### Coding Style
- **Typing:** Extensive use of Python type hints and `from __future__ import annotations`.
- **Modularity:** Logic is partitioned into "Systems" (found in `game/systems/`) to keep `GameWorld` clean.
- **Configuration:** Avoid hardcoding values; use `game/settings.py`.

### Entity-Component Style
While not a strict ECS, the project follows a similar pattern where `Microbot` is a data-rich entity and `Systems` operate on collections of these entities.

### Testing
Currently, there is no automated test suite. Manual testing via the `SandboxScene` is the primary validation method.

# Desktop Virtual Pet Companion System

A desktop virtual pet that lives in your system tray and floats as a transparent overlay window. Interact with it by clicking, feeding, playing, and watching it react with animated emotions.

## Features

- Animated pet with behavior state machine (idle, happy, hungry, sleepy, playing, eating, sleeping, sad)
- Time-based stat decay (hunger, energy, happiness)
- Interaction history with fast indexed queries
- System tray integration with context menu
- Transparent frameless overlay window
- JSON file-based storage (no database required)
- Configurable behavior rates and window settings

## Tech Stack

- **Backend:** Python 3.11+, FastAPI, uvicorn
- **Frontend:** Vue 3, Vite, TypeScript, Pinia
- **Desktop:** pywebview (transparent window), pystray (system tray)
- **Storage:** JSON files with atomic writes
- **Packaging:** PyInstaller

## Quick Start

### Development

```bash
# Install Python dependencies
pip install -r requirements-dev.txt

# Install frontend dependencies
cd frontend
npm install
cd ..

# Run backend (API server)
python -m uvicorn backend.main:create_app --factory --reload --port 18721

# Run frontend dev server (in another terminal)
cd frontend
npm run dev
```

The frontend dev server proxies `/api` requests to the backend at `:18721`.

### Run as Desktop App

```bash
python -m backend.app
```

This starts the API server, system tray icon, and transparent pet window.

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend --cov-report=term-missing

# Run only unit tests
pytest tests/unit/

# Run performance tests
pytest -m performance

# Skip performance tests
pytest -m "not performance"
```

## Build Executable

```bash
# Full build (tests + frontend + PyInstaller)
python build.py

# Skip tests
python build.py --skip-tests

# Test only
python build.py --test-only
```

Output: `dist/DesktopPet.exe`

## Project Structure

```
desktop_pets/
├── backend/
│   ├── api/routes/       # Thin API route handlers
│   ├── services/         # Business logic layer
│   ├── models/           # Pydantic models
│   ├── core/             # File manager, queues, scheduler
│   ├── infrastructure/   # Tray, webview, shutdown
│   └── data/defaults/    # Default JSON configurations
├── frontend/
│   └── src/
│       ├── components/   # Vue components (PetSprite, StatusBubble, etc.)
│       ├── composables/  # Reactive logic (usePetState, useInteraction)
│       ├── stores/       # Pinia state management
│       └── types/        # TypeScript interfaces
├── tests/
│   ├── unit/             # Service and core logic tests
│   ├── integration/      # API endpoint tests
│   └── e2e/              # Full lifecycle tests
├── build.py              # Build automation
├── build.spec            # PyInstaller configuration
└── requirements.txt      # Python dependencies
```

## Architecture

### Six Modules

1. **File Manager** (`core/file_manager.py`) - Atomic JSON I/O with corruption recovery
2. **Behavior Engine** (`services/behavior_service.py`) - Pet state machine with priority-based transitions
3. **Interaction Service** (`services/interaction_service.py`) - Event recording with in-memory indexed queries
4. **API Routes** (`api/routes/`) - Thin forwarding layer, no business logic
5. **Frontend** (`frontend/src/`) - Transparent overlay with CSS-animated pet
6. **Config/Log/Cache** - JSON config, structured logging, TTL cache

### API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/pet/state` | Get pet state |
| PATCH | `/api/pet/state` | Partial update |
| POST | `/api/pet/behavior/trigger` | Execute action |
| POST | `/api/interactions` | Record event |
| GET | `/api/interactions` | Query history |
| GET | `/api/config` | Get config |
| PUT | `/api/config` | Update config |

### Data Files (user_data/)

- `config.json` - Application configuration
- `pet_state.json` - Current pet state and stats
- `interactions.json` - Interaction history
- `logs/` - Structured JSON line logs (daily rotation)
- `backups/` - Automatic backups of corrupted files

## Performance

- 10,000+ interaction records: query < 1 second (in-memory index)
- Memory usage: < 300MB typical (within 500MB budget)
- Atomic writes prevent corruption on crash
- Debounced write queue coalesces rapid state changes

## Configuration

Edit `user_data/config.json` or use the API:

```json
{
  "pet": { "name": "Pixel", "species": "cat" },
  "window": { "always_on_top": true, "opacity": 1.0 },
  "behavior": {
    "decay_interval_seconds": 60,
    "hunger_rate": 0.5,
    "energy_rate": -0.3,
    "happiness_rate": -0.2
  }
}
```

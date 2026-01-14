# Gothonweb Adventure

A Flask-based interactive text adventure inspired by "Gothon from Planet Percal #25". Navigate rooms, solve encounters, and take on a cinematic battle against a Gothon with animated UI flourishes (typing effects, card transitions, intro briefing).

## Features
- Room-based adventure with actions and dynamic room descriptions.
- Deterministic bomb/pod codes for testing (override with `BOMB_CODE` / `RIGHT_POD`).
- Cinematic intro briefing with typing and delayed CTA.
- In-game typing animation, staged UI reveals, and transition effects.
- Battle system (Attack/Defend/Heal, stamina, danger state, victory/defeat epilogues).
- Basic multi-map scaffold (default map provided).
- Test suite using pytest.

## Requirements
- Python 3.10+ (tested on 3.13)
- pip

## Setup
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt  # if present; otherwise install Flask and pytest
pip install flask pytest
```

## Run the app
```bash
FLASK_APP=app.py FLASK_ENV=development flask run
```
Then open http://127.0.0.1:5000/

## Tests
```bash
pytest
```

## Environment knobs
- `BOMB_CODE`: override the default bomb keypad code (default `123`).
- `RIGHT_POD`: override the winning escape pod (default `2`).

## Gameplay tips
- Start at the intro screen, read the briefing, then click Next.
- In Central Corridor, type an action like `tell a joke` or `fight` to enter the battle.
- Battle: choose Attack/Defend/Heal (heals are limited); watch stamina and danger warnings.
- Winning the battle advances you toward the Armory; losing routes to a death scene.

## Project structure
- `app.py` — Flask routes and session flow.
- `gothonweb/planisphere.py` — Rooms, map registry, and deterministic codes.
- `gothonweb/battle.py` — Battle engine.
- `templates/` — HTML templates with animations (intro, game, battle, death, layout).
- `tests/` — pytest coverage for map logic and app routes.

## Notes
- Secret key in `app.py` is for local/demo only; change for production.
- Multi-map support is scaffolded; extend `GAME_MAPS` in `planisphere.py` to add new maps.

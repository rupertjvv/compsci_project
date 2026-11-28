# Cosmic Conquistadors

A retro arcade space shooter written in Python. You control a turret defending against a descending
alien invasion. Clear a wave and the next one arrives faster and drops more bombs, so it keeps going
until they reach the ground or shoot you off it. Every third level the top row spawns as elite
enemies that take three hits, and the three shields in front of you degrade as they absorb fire.

Built as a three person group project for Computer Science E 214 at Stellenbosch University, 2025.
Awarded 100%.

## Running it

Requires Python 3.12 and Windows. The Windows dependency is `winsound`, used instead of the
university's `stdaudio` because `stdaudio` cannot play asynchronously, and blocking the game loop
every time a laser fires is not playable.

```
python main.py
```

Turn your system audio on. A and D move the turret, Q and E rotate it, and space fires. H shows the
help screen with the rest of the controls, and X quits.

## Tests

```
python -m unittest discover -s tests
```

No display, no pygame and no third party packages, on any platform. `tests/headless.py` registers a
recording stand-in under the name `stddraw` before the game modules are imported. That works because
every module only touches the graphics library inside `draw()` and in the canvas setup in
`GameState.__init__`, so the tests can build a real `GameState`, run real frames through
`update_playing()` and assert on what would have been drawn.

## How it fits together

Everything that exists on screen inherits from `GameObject`, which owns position tracking and
declares `update()` and `draw()` for subclasses to override: `Shooter`, `Missile`, `Bomb`, `Shield`
and `Enemy`, with `EliteEnemy` extending `Enemy`. That keeps position handling in one place instead
of repeated across six constructors.

`GameState` drives everything through a single state variable with four values: `title`, `playing`,
`level_up` and `game_over`. Each frame the run loop dispatches on the current state to the matching
update and draw pair.

Collision detection uses two approaches, chosen by the shapes involved rather than applied
uniformly: circle to circle for bombs against the turret, and point in rectangle for projectiles
against shields.

`game_state.py` is the core of the project at about 640 lines, and `constants.py` holds every
tunable value in one place. `stddraw.py` and `picture.py` are the university supplied graphics
library, not our work, committed so the project runs standalone.

## Who wrote what

**Rupert Jansen van Vuuren**
Authored `enemy_formation.py`, `game_object.py`, `game_state.py` and `shields.py`. Designed and built
the main game loop, the state machine, collision detection and the rendering pipeline. Created the
UI, HUD, menus and the visual space aesthetic including star generation and colour work. Built the
shield degradation mechanics and hitboxes. Redesigned the drawing routines in `enemy.py`,
`elite_enemy.py` and `shooter.py`. Co-authored `constants.py`.

**Jandre Truter**
Authored `bomb.py`, `enemy.py`, `missile.py`, `shooter.py` and `main.py`. Built player movement,
turret rotation limits and missile firing. Integrated the audio system in `game_state.py` including
menu music, asynchronous effects and loop management. Implemented the scrolling star background and
fixed input capitalisation handling. Co-authored `constants.py`.

**Vutomi Khoza**
Authored `elite_enemy.py`, designing the boss mechanics, health tracking and the custom visual
geometry for elite variants. Co-authored `constants.py`, adding the elite enemy configuration.

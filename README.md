# Cosmic Conquistadors

[![tests](https://github.com/rupertjvv/compsci_project/actions/workflows/tests.yml/badge.svg)](https://github.com/rupertjvv/compsci_project/actions/workflows/tests.yml)

A retro arcade space shooter written in Python. You control a turret defending against a descending
alien invasion. Clear a wave and the next one arrives faster and drops more bombs, so it keeps going
until they reach the ground or shoot you off it.

Built as a three person group project for Computer Science E 214 at Stellenbosch University, 2025.
Awarded 100%.

---

## Running it

Requires **Python 3.12** and **Windows**. The Windows dependency is `winsound`, used instead of the
university's `stdaudio` because `stdaudio` cannot play asynchronously, and blocking the game loop
every time a laser fires is not playable.

```
python main.py
```

Turn your system audio on. Arrow keys move and rotate the turret, space fires.

## Tests

```
python -m unittest discover -s tests
```

No display, no pygame and no third party packages needed, on any platform. `tests/headless.py`
registers a recording stand-in under the name `stddraw` before the game modules are imported, which
works because every module only touches the graphics library from inside `draw()` and from the
canvas setup in `GameState.__init__`. Tests can therefore build a real `GameState`, run real frames
through `update_playing()`, and assert on what would have been drawn.

The suite covers missile ballistics, the shield hit test and degradation, turret clamping and
recharge, formation layout, wall bouncing and speed scaling, every collision path, and the
level up, life loss and game over transitions.

---

## Architecture

### Class hierarchy

Everything that exists physically on screen inherits from `GameObject`, which owns x and y position
tracking and declares `update()` and `draw()` for subclasses to override. That keeps position
handling in one place instead of repeated across six constructors.

```
GameObject
├── Shooter
├── Missile
├── Bomb
├── Shield
└── Enemy
    └── EliteEnemy
```

### State machine

`GameState` drives everything through a single state variable with four values: `title`, `playing`,
`level_up` and `game_over`. Each frame the run loop dispatches on the current state to the matching
update and draw pair. Space on the title screen starts a game, clearing every enemy triggers
`level_up` which auto advances on a timer, and losing the last life triggers `game_over`, which
returns to the title.

### Collision detection

Two approaches, chosen by the shapes involved rather than applied uniformly:

- **Circle to circle**, for bombs against the turret. Straight line distance between centres via
  `sqrt(dx² + dy²)`, compared against the sum of the radii.
- **Point in rectangle**, for projectiles against shields. The projectile position is tested against
  all four shield edges.

### Encapsulation

State stays inside the class that owns it. `Shooter`'s recharge timer is never touched from outside;
`GameState` only asks `can_shoot()` and calls `shoot()`. `Shield` exposes `hit()` and
`is_destroyed()` rather than its hp. Each class stays responsible for its own rules.

---

## Features

- **Infinite progressive levels.** Each wave increases enemy horizontal speed and bomb drop frequency.
- **Elite enemies.** Every third level the top row spawns as an `EliteEnemy` subclass taking three
  hits, shifting green to orange to red as it takes damage.
- **Destructible shields.** Three barriers with a 4 hit hp system, recolouring yellow to orange to
  dark red as they degrade.
- **Enemies return fire.** Per frame random chance of dropping a bomb that damages the player or shields.
- **Lives and scoring.** Three lives, with a session high score on the HUD and the game over screen.
- **Audio.** Asynchronous effects and looping menu music via `winsound.SND_ASYNC | SND_LOOP`. Sources
  from kenney.nl and pixabay, retrimmed in Audacity to signed 16 bit PCM, which is what `winsound`
  requires.
- **Animated starfield.** Procedurally generated stars with varied brightness and colour tint.

---

## Modules

| File | What it does |
|---|---|
| `main.py` | Entry point. Builds `GameState` and runs the loop. |
| `game_state.py` | Main loop, state machine, input handling, HUD, menus, rendering. The core of the project at ~640 lines. |
| `game_object.py` | Base class for every on screen entity. |
| `enemy_formation.py` | Owns the enemy grid: building, marching, descending, bomb drops, hit detection. |
| `enemy.py` / `elite_enemy.py` | Individual aliens and the three hit boss variant. |
| `shooter.py` | Player turret: movement, rotation limits, firing and recharge. |
| `missile.py` / `bomb.py` | Player and enemy projectiles. |
| `shields.py` | Destructible barriers with hp and hit testing. |
| `constants.py` | All tunable values in one place: sizes, speeds, radii, scores. |
| `color.py` | Colour definitions used across the UI and entities. |

`stddraw.py` and `picture.py` are the university supplied graphics library, not our work. They are
committed so the project runs standalone.

---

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

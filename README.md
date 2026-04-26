# cosmic-conquistadors Group 1
Cosmic conquistadors is a retro arcade space shooter game built in Python. The player controls a turret to defend against a alien invasion before they reach the player or fight back against the turret!

Authors:
Jandre Truter 28903021
Rupert Jansen Van Vuuren 29138868
Vutomi Khoza 22749853

Dependencies:
-Python 3.x (3.12.3 in our case) installed.
-Windows OS (required for winsound).
-Libraries (all included in venv,python,windows): math,random,sys,winsound,stddraw


How to run:
-Open powershell terminal and enable virtual environment supplied by university (3.12.3)
-Go to directory with main.py file
-Ensure system audio is turned on and run: "python main.py"
-Enjoy and try to stay alive and beat your high score!


Python concepts researched:
-Tuples: Variables grouped in parentheses, like (x, y) or returning multiple values like return tip_x, tip_y, self.angle. A tuple is basically a list that is unchangeable.
-Type hinting: Like in function definitions -> bool: or x:float. Mainly for debugging with mypy.
-Usage of winsound instead of stdaudio. Stdaudio does not support asynchronous playback. Therefore winsound is used to bypass this. Flags can be stacked in the argument with | operator. Like: winsound.SND_ASYNC | winsound.SND_LOOP.
-Inheritance and method overriding: GameObject acts as a base class with placeholder update() and draw() methods. Each subclass (Shooter, Missile, Bomb, Shield, Enemy) inherits from it and overrides these methods with its own logic. This avoids repeating x/y position setup across every class.
-Encapsulation: Internal state is kept inside the class that owns it and only exposed through methods. For example, the recharge timer in Shooter is never accessed directly from outside — GameState only calls can_shoot() and shoot(). Similarly Shield exposes is_destroyed() and hit() rather than its hp directly. This keeps each class responsible for its own logic.


OOP Class Hierarchy:
GameObject is the base class. All game entities inherit from it for shared x/y position tracking.

  GameObject
  - Shooter
  - Missile
  - Bomb
  -  Shield
  - Enemy
      - EliteEnemy


Collision Detection:
Two different collision approaches are used depending on the shapes involved:
-Circle collision (Pythagorean distance): Used for bomb vs shooter. The straight-line distance between centres is calculated using sqrt((dx)^2 + (dy)^2). If the distance is less than the sum of both radii, a collision is detected.
-Rectangle boundary check: Used for projectiles against shields. The x and y position of the projectile is checked against the 4 edges of the rectangle from the shield (left, right, top, bottom). If it falls inside all four, a hit is confirmed.


Game State Machine:
GameState uses a single string variable (self.state) to track what the game is currently doing. The 4 states are: "title", "playing", "level_up" and "game_over". Each frame, the run() loop checks the state and calls the update/draw functions. Pressing space on the title starts the game, clearing all enemies triggers level_up which auto-advances after a short timer, losing all lives triggers game_over which auto-returns to title.


Audio Setup:
-Found Audio files free at: kenney.nl/assets/sci-fi-sounds and kenney.nl/assets/interface-sounds and https://pixabay.com/music/video-games-space-invaders-classic-arcade-game-116826/ and https://pixabay.com/sound-effects/film-special-effects-game-over-arcade-6435/
-Used Audacity to format and trim sound file into signed 16-bit PCM .wav format (required for winsound)
-Asynchronous playback so that game doesnt stop when sound plays (winsound.SND_ASYNC) 

Additional features:
-Improved Graphics: Redone the visual aesthetic. Added a space background with animated stars. Stars are generated with variable brightness and color tints. Enemies have different colored designs and the UI includes a styled title screen with text and dynamic color prompts.
-Add Sounds & Music: Implemented native windows audio (winsound) for asynchronous playback. Included looping background music for the main menu and help screens, with sound effects for laser fire, turret destruction, leveling up and gameover.
-Leaderboard / High Score Screen: At top of HUD it displays the highest score achieved during the current play session, which is also displayed on the final Game Over screen.
-Progressively Harder Levels: Implemented an infinite level system. Upon clearing a wave, the game continues to the next level where both the base horizontal movement speed of the enemies and their bomb-drop frequency dynamically increases.
-Extra Lives: Player starts with 3 lives (represented as squares on the bottom right of screen).
-Enemies Counterattack: Enemies have a random chance, frame-by-frame of dropping bombs (bomb.py) that travel downward to destroy the player or damage shields.
-Bunkers (Shields): Implemented three barriers (shields.py) that protect the player. They use a custom hp system and changing colour depending on their health.
-Hit-Points & Different Enemy Types: (Shield HP) Shields take 4 hits to destroy, dynamically changing color (Yellow -> Orange -> Dark Red) as they take damage.
-Elite Enemies (Bosses): Created an "EliteEnemy" subclass. Every 3rd level, the top row spawns as Elite variant that require 3 hits to destroy, visually changing in color (Green -> Orange -> Red) with each hit.


Summary of files in project:

bomb.py
Class: Bomb
A subclass of GameObject representing a bomb dropped by enemies toward the shooter.
Functions:
 - __init__
 - update
 - is_on_screen
 - is_active
 - deactivate
 - draw


constants.py
Game configuration values. All adjustable game settings (window size, speeds, radi, scores) are defined here for easy tuning.


elite_enemy.py
Class: EliteEnemy
A subclass of Enemy representing a stronger enemy that takes 3 hits to kill, appearing as a boss round every 3rd level.
Functions:
 - __init__
 - destroy
 - draw


enemy.py
Class: Enemy
A subclass of GameObject representing an individual alien in the invasion grid with color, score, and health states.
Functions:
 - __init__
 - get_base_x
 - get_base_y
 - get_score
 - is_alive
 - destroy
 - set_position
 - draw


enemy_formation.py
Class: EnemyFormation
Manages the grid of enemies as a group. Handles building the formation, moving and descending, dropping bombs, and checking collisions.
Functions:
 - __init__
 - update
 - draw
 - check_missile_hit
 - all_dead
 - reached_ground
 - touches_shooter
 - get_bombs


game_object.py
Class: GameObject
The base parent class for all physical entities in the game, handling standard x and y position tracking.
Functions:
 - __init__
 - get_x
 - get_y
 - update
 - draw


game_state.py
Class: GameState
The main game loop and controller. Manages game states (title, playing, level up, game over), updates all objects, handles drawing to the screen, and processes keyboard input.
Functions:
 - __init__
 - create_stars
 - create_shields
 - run
 - handle_input
 - handle_title_input
 - handle_playing_input
 - start_game
 - next_level
 - lose_life
 - game_over
 - update_playing
 - update_level_up
 - update_game_over
 - draw_stars
 - draw_hud
 - draw_title
 - draw_playing
 - draw_help
 - draw_level_up_overlay
 - draw_game_over


main.py
The entry point for Cosmic Conquistadors. Creates the GameState object and runs the main loop.
Functions:
 - main


missile.py
Class: Missile
A subclass of GameObject representing a projectile fired from the player's turret that travels in a straight line.
Functions:
 - __init__
 - update
 - is_on_screen
 - is_active
 - deactivate
 - draw


shields.py
Class: Shield
A subclass of GameObject representing a defensive barrier that takes damage when hit by projectiles.
Functions:
 - __init__
 - hit
 - is_destroyed
 - get_hp
 - check_hit
 - draw


shooter.py
Class: Shooter
A subclass of GameObject representing the player-controlled turret that handles movement, rotation, and firing.
Functions:
 - __init__
 - move_left
 - move_right
 - stop_moving
 - rotate_left
 - rotate_right
 - stop_rotating
 - update
 - can_shoot
 - shoot
 - get_turret_tip
 - get_angle
 - reset_position
 - draw


Authorship Summary:

Jandre Truter
- Authored `bomb.py`, `enemy.py`, `missile.py`, `shooter.py`, and `main.py`.
- Developed the player's movement, turret rotation limits, and missile firing logic using math libraries.
- Integrated all audio features in `game_state.py`, including background menu music, asynchronous sound effects for shooting and destruction, and loop management.
- Implemented the animated scrolling star background and fixed input capitalization handling in `game_state.py`.
- Co-authored `constants.py`.

Rupert Jansen van Vuuren
- Authored `enemy_formation.py`, `game_object.py`, `game_state.py`, and `shields.py`.
- Designed and implemented the main game loop, state machine, collision detection (Pyth), and rendering logic.
- Created the game's UI/HUD, menus, and visual space aesthetic (star generation, colors, and layout).
- Built the shield degradation mechanics and hitboxes.
- Redesigned visual drawing functions in `enemy.py`, `elite_enemy.py`, and `shooter.py`.
- Co-authored `constants.py`.

Vutomi Khoza
- Authored `elite_enemy.py`, designing the boss mechanics, health tracking, and custom visual geometry for elite variants.
- Co-authored `constants.py`, specifically adding elite enemy configurations.
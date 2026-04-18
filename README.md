# cosmic-conquistadors


TODO
self documentation
tuple documentation
fun feuture make enemy randomly reapear (in enemy.py)?
make bullets bounce of walls

Found Audio files free at: https://kenney.nl/assets/category:Audio
Specifically kenney.nl/assets/sci-fi-sounds
used cloudconvert.com to convert OGG to WAV for std audio


Authors
Jandre Truter
Rupert Jansen Van Vuuren


Completed Files & Class Summaries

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

game_object.py
Class: GameObject
The base parent class for all physical entities in the game, handling standard x and y position tracking.
Functions:
 - __init__
 - get_x
 - get_y
 - update
 - draw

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

--- Files Still Needing Authorship ---
* constants.py
* enemy_formation.py
* game_state.py
* main.py
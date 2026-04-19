# cosmic-conquistadors


TODO
self documentation
tuple documentation
fun feuture make enemy randomly reapear (in enemy.py)?
make bullets bounce of walls

Audio Setup:
-Found Audio files free at: kenney.nl/assets/sci-fi-sounds and kenney.nl/assets/interface-sounds and https://pixabay.com/music/video-games-space-invaders-classic-arcade-game-116826/ and https://pixabay.com/sound-effects/film-special-effects-game-over-arcade-6435/
-Used Audacity to format and trim sound file into signed 16-bit PCM .wav format (required for winsound)
-Somtimes used Audacity's amplify effect to make sound louder
-Asynchronous playback so that game doesnt stop when sound plays (winsound.SND_ASYNC) 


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
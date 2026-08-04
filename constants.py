"""
constants.py - Game config values for Cosmic Conquistadors
All adjustable game settings are defined here for easy tuning and reference
Author: Rupert and Jandre and Vutomi
"""

#Window Settings
CANVAS_WIDTH = 700
CANVAS_HEIGHT = 600

#Shooter Settings
SHOOTER_Y = 0.08             # y position of shooter centre
SHOOTER_RADIUS = 0.028       # body radius
SHOOTER_SPEED = 0.012        # horizontal speed per frame
TURRET_LENGTH = 0.05         # length of the turret line
TURRET_ROTATE_SPEED = 2.5    # degrees of rotation per frame
TURRET_MIN_ANGLE = 10        # minimum angle from horizontal (right)
TURRET_MAX_ANGLE = 170       # maximum angle from horizontal (left)

#Missile Settings
MISSILE_SPEED = 0.016        # speed per frame
MISSILE_RADIUS = 0.005       # drawing radius
RECHARGE_FRAMES = 18         # frames between consecutive shots

#Enemy Settings
ENEMY_ROWS = 3               # violet / cyan / light blue, top row scores highest
ENEMY_COLS = 5
ENEMY_RADIUS = 0.024         # body radius
ENEMY_SPACING_X = 0.10       # horizontal gap between enemy centres
ENEMY_SPACING_Y = 0.07       # vertical gap between rows
ENEMY_START_X = 0.20         # x of first column
ENEMY_START_Y = 0.85         # y of top row
ENEMY_SPEED_X = 0.003        # base horizontal speed per frame
ENEMY_DESCENT = 0.04         # how far enemies drop when hitting a wall
GROUND_LEVEL = 0.05          # y below which enemies "reach ground"

#Bomb Settings (Extension)
BOMB_SPEED = 0.007           # downward speed per frame
BOMB_RADIUS = 0.006          # drawing radius
BOMB_CHANCE = 0.008          # probability per frame that a bomb is dropped

#Shield Settings (Extension)
SHIELD_WIDTH = 0.09          # full width of shield rectangle
SHIELD_HEIGHT = 0.035        # full height
SHIELD_Y = 0.20              # y position of shield centres
SHIELD_MAX_HP = 4            # hit points before destruction
NUM_SHIELDS = 3              # number of shields

#Game Settings
STARTING_LIVES = 3           # lives at the start
GAME_OVER_DELAY = 120        # frames before auto-restart from game over
LEVEL_UP_DELAY = 60          # frames showing "level complete" message
FPS_DELAY = 30               # milliseconds per frame (~33 fps)
NUM_STARS = 60               # background star count

#Score Values per Enemy Row
SCORE_TOP_ROW = 30           # top row (hardest / furthest)
SCORE_MID_ROW = 20           # middle row
SCORE_BOT_ROW = 10           # bottom row (closest / easiest)
SCORE_ELITE = 50             # elite enemy (3 hits to destroy)

#Elite Enemy Settings (Extension - Vutomi Khoza)
ELITE_ENEMY_HEALTH = 3       # hit points for the elite enemy

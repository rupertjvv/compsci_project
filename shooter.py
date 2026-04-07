"""
shooter.py - Turret that player controls.
Module handels horizontal movement, turret rotation, and missile firing.
Author: [Your Name]
"""

import math
import stddraw  # type: ignore
from game_object import GameObject
from constants import (SHOOTER_Y, SHOOTER_RADIUS, SHOOTER_SPEED,
                       TURRET_LENGTH, TURRET_ROTATE_SPEED,
                        TURRET_MIN_ANGLE,
                       TURRET_MAX_ANGLE, RECHARGE_FRAMES)


class Shooter(GameObject):
    #Player's moveable and rotatable turret

    def __init__(self):
        #Creates a new turret in middle at bottom of screen
        super().__init__(0.5, SHOOTER_Y)
        self.angle = 90   # turret angle in degrees (90 is straight up)
        self.moving = 0                   # -1 left, 0 stop, 1 right
        self.rotating = 0                 # 1 counter-clockwise, -1 clockwise
        self.recharge = 0                 # frames till next shot allowed

    #Movement Controls

   
    def move_left(self):
        #Make turret moving to left horizontal
        self.moving = -1

   
    def move_right(self):
        #Make turret moving to right horizontal
        self.moving = 1

   
    def stop_moving(self):
        #Stop horizontal movement
        self.moving = 0

    #Turret Rotation Controls

   
    def rotate_left(self):
        #Start counter clockwise turret movement
        self.rotating = 1

   
    def rotate_right(self):
        #Start clockwise turret movement
        self.rotating = -1

   
    def stop_rotating(self):
        #Stop turret rotation
        self.rotating = 0

    #Update

   
    def update(self):
        #Update position + turret angle + recharge each frame

        #Horizontal movement
        self.x += self.moving * SHOOTER_SPEED

        #Restrict turret to screen edges
        if self.x < SHOOTER_RADIUS:
            self.x = SHOOTER_RADIUS
        if self.x > 1.0 - SHOOTER_RADIUS:
            self.x = 1.0 - SHOOTER_RADIUS

        #Turret rotation
        self.angle += self.rotating * TURRET_ROTATE_SPEED

        #Restrict turret angle so cant go below horizontal
        if self.angle < TURRET_MIN_ANGLE:
            self.angle = TURRET_MIN_ANGLE
        if self.angle > TURRET_MAX_ANGLE:
            self.angle = TURRET_MAX_ANGLE

        #Decrease recharge timer
        if self.recharge > 0:
            self.recharge -= 1

    #Shooting

   
    def can_shoot(self) -> bool:
        #Return True if the turret is ready to shoot 
        return self.recharge <= 0

   
    def shoot(self) -> tuple:
        #Shoot a missile. Returns tip_x, tip_y, angle for creating missile.
        self.recharge = RECHARGE_FRAMES
        tip_x, tip_y = self.get_turret_tip()
        return tip_x, tip_y, self.angle

    #Helpers

   
    def get_turret_tip(self) -> tuple:
        #Calculate x, y position of the turret tip
        rad = math.radians(self.angle)
        tip_x = self.x + TURRET_LENGTH * math.cos(rad)
        tip_y = self.y + TURRET_LENGTH * math.sin(rad)
        return tip_x, tip_y

   
    def get_angle(self) -> float:
        """Return the current turret angle in degrees."""
        return self.angle

   
    def reset_position(self):
        """Reset the shooter to its starting state."""
        self.x = 0.5
        self.angle = 90
        self.moving = 0
        self.rotating = 0
        self.recharge = 0

    # ---- Drawing ----

   
    def draw(self):
        """Draw the shooter body and turret."""
        # Body - yellow filled circle
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.filledCircle(self.x, self.y, SHOOTER_RADIUS)

        # Body outline
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setPenRadius(0.002)
        stddraw.circle(self.x, self.y, SHOOTER_RADIUS)

        # Turret - green line from centre to tip
        tip_x, tip_y = self.get_turret_tip()
        stddraw.setPenColor(stddraw.color.GREEN)
        stddraw.setPenRadius(0.005)
        stddraw.line(self.x, self.y, tip_x, tip_y)

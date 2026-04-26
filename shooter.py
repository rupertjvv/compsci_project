"""
shooter.py - Turret that player controls.
Module handels horizontal movement, turret rotation, and missile firing.

This class acts as a subclass of GameObject.

It accounts for the player's turret behaviour:
 - move_left()
 - move_right()
 - stop_moving()
 - rotate_left()
 - rotate_right()
 - stop_rotating()
 - update()
 - can_shoot()
 - shoot()
 - get_turret_tip()
 - get_angle()
 - reset_position()
 - draw()
 
Author: Jandre

"""

import math
import stddraw  # type: ignore
from game_object import GameObject
from constants import (SHOOTER_Y, SHOOTER_RADIUS, SHOOTER_SPEED,
                       TURRET_LENGTH, TURRET_ROTATE_SPEED,
                       TURRET_MIN_ANGLE,
                       TURRET_MAX_ANGLE, RECHARGE_FRAMES)


class Shooter(GameObject):

    #Jandre - Created function, initialised turret in middle at bottom of screen with default states
    def __init__(self):
        super().__init__(0.5, SHOOTER_Y) # inherits from gameObject for x/y position (x fixed at 0.5)

        self.angle = 90   # turret angle in degrees (90 is straight up)
        self.moving = 0                   # -1 left, 0 stop, 1 right
        self.rotating = 0                 # 1 counter-clockwise, -1 clockwise
        self.recharge = 0                 # frames till next shot allowed

    #Jandre - Created function, sets moving state to left horizontal
    def move_left(self):
        self.moving = -1

    #Jandre - Created function, sets moving state to right horizontal
    def move_right(self):
        self.moving = 1

    #Jandre - Created function, stops horizontal movement
    def stop_moving(self):
        self.moving = 0

#Jandre - Created function, sets rotating state to counter-clockwise
    def rotate_left(self):
        self.rotating = 1

    #Jandre - Created function, sets rotating state to clockwise
    def rotate_right(self):
        self.rotating = -1

    #Jandre - Created function, stops turret rotation
    def stop_rotating(self):
        self.rotating = 0

    #Jandre - Restructured function, handels position updates, boundaries, rotation limits, and recharge timer
    def update(self):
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
            self.recharge -= 1 # ie. decreases once per frame

    #Jandre - Created function, returns true if recharge timer is ready to shoot
    def can_shoot(self) -> bool:
        return self.recharge <= 0

    #Jandre - Created function, resets recharge timer and returns tip coordinates and angle for missile creation
    def shoot(self) -> tuple:
        self.recharge = RECHARGE_FRAMES
        tip_x, tip_y = self.get_turret_tip()
        return tip_x, tip_y, self.angle # ie return format is (tip_x, tip_y, self.angle) for tuple

    #Jandre - Created function, uses math libraries to calculate x, y position of turret tip based on angle
    def get_turret_tip(self) -> tuple:
        rad = math.radians(self.angle)
        tip_x = self.x + TURRET_LENGTH * math.cos(rad)
        tip_y = self.y + TURRET_LENGTH * math.sin(rad)
        return tip_x, tip_y

    #Jandre - Created function, returns the current turret angle in degrees
    def get_angle(self) -> float:
        return self.angle 

    #Jandre - Created function, resets all turret variables to their default starting conditions
    def reset_position(self):
        self.x = 0.5
        self.angle = 90
        self.moving = 0
        self.rotating = 0
        self.recharge = 0

    #Jandre - Restructured function, draws the yellow circle body and calculates the green turret line
    #Rupert - Updated colours, changed outline to gray and turret to cyan to fit the game theme
    def draw(self):
        #Body: yellow filled circle
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.filledCircle(self.x, self.y, SHOOTER_RADIUS)

        #Body outline, changed to gray so it doesnt look as harsh against the navy background
        stddraw.setPenColor(stddraw.color.GRAY)
        stddraw.setPenRadius(0.002)
        stddraw.circle(self.x, self.y, SHOOTER_RADIUS)

        #Turret: changed from green to cyan to match the colour scheme better
        tip_x, tip_y = self.get_turret_tip()
        stddraw.setPenColor(stddraw.color.CYAN)
        stddraw.setPenRadius(0.005)
        stddraw.line(self.x, self.y, tip_x, tip_y)
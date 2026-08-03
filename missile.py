"""
missile.py - Projectile fired from turret.
Travels in a straight line at the angle the turret was pointing.

This class acts as a subclass of GameObject.

It accounts for the missile behaviour:
 - update()
 - is_on_screen()
 - is_active()
 - deactivate()
 - draw()

Author: Jandre

"""

import math
import stddraw  # type: ignore
from game_object import GameObject
from constants import MISSILE_SPEED, MISSILE_RADIUS


class Missile(GameObject):

    #Jandre - Created function, calculates velocitys and sets active state.
    #Jandre - Fixed the angle to be in radians instead of degrees, and added the speed constant to the velocity calculation
    def __init__(self, x: float, y: float, angle: float):
        super().__init__(x, y)
        rad = math.radians(angle)
        self.vx = MISSILE_SPEED * math.cos(rad)
        self.vy = MISSILE_SPEED * math.sin(rad)
        self._active = True

    #Jandre - Created function, moves the missle along trajectory
    def update(self):
        self.x += self.vx
        self.y += self.vy

    #Jandre - Created function, checks if missle is still inside screen, returns true if it is, false if it isn't
    def is_on_screen(self) -> bool:
        return 0 <= self.x and self.x <= 1 and 0 <= self.y and self.y <= 1

    #Jandre - Created function, returns true if missle is active and on screen
    def is_active(self) -> bool:
        return self._active and self.is_on_screen() # only returns true if both are true

    #Jandre - Created function, disables missle when hits something
    def deactivate(self):
        self._active = False

    #Jandre - Created function, draws the missle as a white circle.
    #Jandre - Added missle radius constant to the circle drawing function
    def draw(self):
        if not self.is_active():
            return
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.filledCircle(self.x, self.y, MISSILE_RADIUS)

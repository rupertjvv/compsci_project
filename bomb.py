"""
bomb.py - Bomb dropped by enemies toward the shooter.
Extension: Enemy counterattack feature.

This class acts as a subclass of GameObject.

It accounts for the bomb behaviour:
 - update()
 - is_on_screen()
 - is_active()
 - deactivate()
 - draw()

Author: Jandre

"""

import stddraw  # type: ignore
from game_object import GameObject
from constants import BOMB_SPEED, BOMB_RADIUS


class Bomb(GameObject):

    #Jandre - Created function, spawns bomb at alien pos and makes it active
    def __init__(self, x: float, y: float):
        super().__init__(x, y)
        self.active = True

    #Jandre - Created function to make the bomb fall down. minus cause it goes down the y axis
    def update(self):
        self.y -= BOMB_SPEED

    #Jandre - Created function, checks if bomb is still above the bottom of the screen (0)
    def is_on_screen(self) -> bool:
        return self.y > 0

    #Jandre - Created function, returns true if bomb is falling and on screen
    def is_active(self) -> bool:
        return self.active and self.is_on_screen() # only true if both are true (AND)

    #Jandre - Created function to turn off bomb when it hits something like a sheild or the player
    def deactivate(self):
        self.active = False

    #Jandre - Created function, draws the bomb as a red dot. Edited the radius to use the bomb radius constant instead of a hard coded val
    def draw(self):
        if not self.is_active():
            return
        stddraw.setPenColor(stddraw.color.RED)
        stddraw.filledCircle(self.x, self.y, BOMB_RADIUS)
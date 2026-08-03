"""
shields.py -  shields that protect the shooter from enemy bombs.
Each shield has hit points and changes colour as it takes damage until destroyed.

This class acts as a subclass of GameObject.

It accounts for shield behaviour:
 - hit()
 - is_destroyed()
 - get_hp()
 - check_hit()
 - draw()

Author: Rupert

"""

import stddraw  # type: ignore
from game_object import GameObject
from constants import SHIELD_WIDTH, SHIELD_HEIGHT, SHIELD_MAX_HP


class Shield(GameObject):

    # Rupert - Created function, initialised shield at (x, y) with max hp
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.hp = SHIELD_MAX_HP

    # Rupert - Created function, reduces hp by one when hit
    def hit(self):
        self.hp -= 1

    # Rupert - Created function, returns true if shield has no hp left
    def is_destroyed(self):
        return self.hp <= 0

    # Rupert - Created function, returns current/remaining hp
    def get_hp(self):
        return self.hp

    # Rupert - Created function, checks if a projectile point is inside the shield rectangle
    def check_hit(self, px, py):

        # skip if already destroyed
        if self.is_destroyed():
            return False

        # edges of rectangle
        left = self.x - SHIELD_WIDTH / 2
        right = self.x + SHIELD_WIDTH / 2
        bottom = self.y - SHIELD_HEIGHT / 2
        top = self.y + SHIELD_HEIGHT / 2

        # return True if point is inside all four edges
        if px >= left and px <= right and py >= bottom and py <= top:
            return True
        return False

    # Rupert - Created function, draws rectangle and changes colour as it gets hit
    # Rupert - Updated colours to yellow, orange and dark red to match the game theme
    def draw(self):

        # Don't draw anything if shield is gone
        if self.is_destroyed():
            return

        # colour goes from yellow to orange to dark red as the shield takes damage (indicates health)
        if self.hp >= 3:
            stddraw.setPenColor(stddraw.color.YELLOW)
        elif self.hp == 2:
            stddraw.setPenColor(stddraw.color.ORANGE)
        else:
            stddraw.setPenColor(stddraw.color.DARK_RED)

        # draw filled rectangle (left, bottom corner start)
        left = self.x - SHIELD_WIDTH / 2
        bottom = self.y - SHIELD_HEIGHT / 2
        stddraw.filledRectangle(left, bottom, SHIELD_WIDTH, SHIELD_HEIGHT)

        # white outline
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setPenRadius(0.001)
        stddraw.rectangle(left, bottom, SHIELD_WIDTH, SHIELD_HEIGHT)

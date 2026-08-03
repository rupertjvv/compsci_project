"""
This class acts as the Parent class for Shield, Shooter and Missile subclasses

It accounts for position tracking:
 - x,y
 - get_x, get_y
 - update()
 - draw()

Author: Rupert

"""


class GameObject:

    # Rupert - Created function, initialised x and y start position attributes
    def __init__(self, x, y):
        self.x = x  # horizontal position
        self.y = y  # vertical position

    # Rupert - Created function, made function return current x position 
    def get_x(self):
        return self.x

    # Rupert - Created function, made function return current y position
    def get_y(self):
        return self.y

    # Rupert - Created function, placeholder that can be overwritten to update position each frame
    def update(self):
        pass

    # Rupert - Created function, placeholder that can be overwritten to draw the object each frame
    def draw(self):
        pass

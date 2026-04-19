"""
enemy.py - Individual enemy in the invasion grid.
Each enemy has a colour, score value, and alive/dead state.

This class acts as a subclass of GameObject.

It accounts for the individual enemy behaviour:
 - get_base_x()
 - get_base_y()
 - get_score()
 - is_alive()
 - destroy()
 - set_position()
 - draw()

Author: Jandre

"""

import stddraw  # type: ignore
from game_object import GameObject
from constants import ENEMY_RADIUS


class Enemy(GameObject):

    #Jandre - Created function, sets up the enemy with its starting grid pos, color, and points
    def __init__(self, base_x: float, base_y: float, color, score_value: int):
        super().__init__(base_x, base_y)
        self.base_x = base_x
        self.base_y = base_y
        self.color = color
        self.score = score_value
        self.alive = True

    #Jandre - Created function to return the original x grid pos
    def get_base_x(self) -> float:
        return self.base_x

    #Jandre - Created function, returns the original grid y position.
    def get_base_y(self) -> float:
        return self.base_y

    #Jandre - Created function, tells the game how many points this alien is worth when shot
    def get_score(self) -> int:
        return self.score

    #Jandre - Created function, returns true if enemy is still alive
    def is_alive(self) -> bool:
        return self.alive

    #Jandre - Created function. took me a bit to figure out why dead aliens were still drawing, fixed it by setting alive to false here instead of trying to delete the object
    def destroy(self):
        self.alive = False

    #Jandre - Edited function, enemy formation uses this to shift the whole grid down and sideways
    def set_position(self, x: float, y: float):
        self.x = x
        self.y = y

    #Jandre - Created function, draws the alien face.
    #Rupert - Updated to dark outline, 2 antennas on the head, black eyes and a a mouth
    def draw(self):
        if not self.alive:
            return

        # black outline
        stddraw.setPenColor(stddraw.color.BLACK)
        stddraw.filledCircle(self.x, self.y, ENEMY_RADIUS * 1.12)

        # body circle in enemy colours
        stddraw.setPenColor(self.color)
        stddraw.filledCircle(self.x, self.y, ENEMY_RADIUS)

        """ 
        
        Rupert - 2 antennae angling outward from the top of the head
        - We use the ENEMY_RADIUS constan as unit of measurement for the line
        - The base starts near the centre (0.15 left or right) and (0.19 up)
        - The tip ends at (0.45 left/right) & 1.4 up, which causes and angle outward
        """
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setPenRadius(0.0015)
        stddraw.line(self.x - ENEMY_RADIUS * 0.15, self.y + ENEMY_RADIUS * 0.9, self.x - ENEMY_RADIUS * 0.45, self.y + ENEMY_RADIUS * 1.4)
        stddraw.line(self.x + ENEMY_RADIUS * 0.15, self.y + ENEMY_RADIUS * 0.9, self.x + ENEMY_RADIUS * 0.45, self.y + ENEMY_RADIUS * 1.4)

        # eyes - black dots
        stddraw.setPenColor(stddraw.color.BLACK)
        stddraw.filledCircle(self.x - ENEMY_RADIUS * 0.32, self.y + ENEMY_RADIUS * 0.2, ENEMY_RADIUS * 0.12)
        stddraw.filledCircle(self.x + ENEMY_RADIUS * 0.32, self.y + ENEMY_RADIUS * 0.2, ENEMY_RADIUS * 0.12)

        # mouth
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setPenRadius(0.002)
        stddraw.line(self.x - ENEMY_RADIUS * 0.3, self.y - ENEMY_RADIUS * 0.25,
                     self.x + ENEMY_RADIUS * 0.3, self.y - ENEMY_RADIUS * 0.25)
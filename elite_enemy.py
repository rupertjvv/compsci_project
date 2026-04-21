"""
elite_enemy.py - stronger enemy that takes 3 hits to kill
shows up in the top row every 3rd level as a boss round

Author: Vutomi Khoza
"""

import stddraw  # type: ignore
from enemy import Enemy
from constants import ENEMY_RADIUS, ELITE_ENEMY_HEALTH


class EliteEnemy(Enemy):

    # Vutomi - Created function, gives the elite enemy more health so it doesnt die in one hit
    # Rupert - colour arg doesnt do anything here, health handles the colour in draw
    """
    Vutomi had a _get_color() function for the colour stages, this was just moved
    inline in draw() since it was only needed in one place anyway
    """
    def __init__(self, base_x: float, base_y: float, color, score_value: int):
        super().__init__(base_x, base_y, color, score_value)
        self.health = ELITE_ENEMY_HEALTH

    # Vutomi - Created function, knocks off a health point, only dies when it hits 0
    def destroy(self):
        self.health -= 1
        if self.health <= 0:
            self.alive = False

    # Vutomi - Created function, draws the elite enemy, colour changes as it takes damage
    # Rupert - made it bigger and redrew the face to match the style in enemy.py
    def draw(self):
        if not self.alive:
            return

        # green full health, orange one hit taken, red on last life
        if self.health >= 3:
            body_color = stddraw.color.GREEN
        elif self.health == 2:
            body_color = stddraw.color.ORANGE
        else:
            body_color = stddraw.color.RED

        # outline bigger than a regular enemy so it stands out as a boss
        stddraw.setPenColor(stddraw.color.BLACK)
        stddraw.filledCircle(self.x, self.y, ENEMY_RADIUS * 1.6)

        # body colour based on health
        stddraw.setPenColor(body_color)
        stddraw.filledCircle(self.x, self.y, ENEMY_RADIUS * 1.45)

        # 3 antennas instead of 2, middle goes straight up, sides angle out
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setPenRadius(0.002)
        stddraw.line(self.x - ENEMY_RADIUS * 0.55, self.y + ENEMY_RADIUS * 1.1,
                     self.x - ENEMY_RADIUS * 0.75, self.y + ENEMY_RADIUS * 1.9)
        stddraw.line(self.x,                        self.y + ENEMY_RADIUS * 1.15,
                     self.x,                        self.y + ENEMY_RADIUS * 2.1)
        stddraw.line(self.x + ENEMY_RADIUS * 0.55, self.y + ENEMY_RADIUS * 1.1,
                     self.x + ENEMY_RADIUS * 0.75, self.y + ENEMY_RADIUS * 1.9)

        """
        Vutomi - eyebrow calculation (diferent to the antennae on enemy.py)
        - enemy.py antennae start near centre and angle outward
        - these start far out (0.6) and angle inward toward centre (0.2)
        - both points sit above the eyes (0.55 and 0.38) so they clear the eye line
        - the inward angle is what makes it look angry
        """
        stddraw.setPenColor(stddraw.color.BLACK)
        stddraw.setPenRadius(0.002)
        stddraw.line(self.x - ENEMY_RADIUS * 0.6,  self.y + ENEMY_RADIUS * 0.55,
                     self.x - ENEMY_RADIUS * 0.2,  self.y + ENEMY_RADIUS * 0.38)
        stddraw.line(self.x + ENEMY_RADIUS * 0.2,  self.y + ENEMY_RADIUS * 0.38,
                     self.x + ENEMY_RADIUS * 0.6,  self.y + ENEMY_RADIUS * 0.55)

        # eyes spaced out a bit more since the body is wider
        stddraw.setPenColor(stddraw.color.BLACK)
        stddraw.filledCircle(self.x - ENEMY_RADIUS * 0.4, self.y + ENEMY_RADIUS * 0.2, ENEMY_RADIUS * 0.15)
        stddraw.filledCircle(self.x + ENEMY_RADIUS * 0.4, self.y + ENEMY_RADIUS * 0.2, ENEMY_RADIUS * 0.15)

        # mouth, wider to fit the bigger face
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setPenRadius(0.002)
        stddraw.line(self.x - ENEMY_RADIUS * 0.42, self.y - ENEMY_RADIUS * 0.3,
                     self.x + ENEMY_RADIUS * 0.42, self.y - ENEMY_RADIUS * 0.3)

"""
bunker.py - Defensive bunker that absorbs missiles and bombs.
Extension: Bunkers that degrade visually when hit.
Author: [Your Name]
"""

import stddraw  # type: ignore
from game_object import GameObject
from constants import BUNKER_WIDTH, BUNKER_HEIGHT, BUNKER_MAX_HP


class Bunker(GameObject):
    """A defensive bunker that blocks projectiles until destroyed."""

    # Author: [Your Name]
    def __init__(self, x: float, y: float):
        """Create a bunker centred at (x, y) with full hit points."""
        super().__init__(x, y)
        self._hp = BUNKER_MAX_HP

    # Author: [Your Name]
    def hit(self):
        """Reduce hit points by one when struck by a projectile."""
        self._hp -= 1

    # Author: [Your Name]
    def is_destroyed(self) -> bool:
        """Return True if the bunker has no hit points left."""
        return self._hp <= 0

    # Author: [Your Name]
    def get_hp(self) -> int:
        """Return remaining hit points."""
        return self._hp

    # Author: [Your Name]
    def check_hit(self, px: float, py: float) -> bool:
        """Check if the point (px, py) is inside this bunker's rectangle."""
        if self.is_destroyed():
            return False
        half_w = BUNKER_WIDTH / 2
        half_h = BUNKER_HEIGHT / 2
        in_x = (self._x - half_w) <= px <= (self._x + half_w)
        in_y = (self._y - half_h) <= py <= (self._y + half_h)
        return in_x and in_y

    # Author: [Your Name]
    def draw(self):
        """Draw the bunker. Colour darkens as hit points decrease."""
        if self.is_destroyed():
            return

        # Colour goes from bright green (full) to gray (nearly gone)
        if self._hp >= 4:
            stddraw.setPenColor(stddraw.color.GREEN)
        elif self._hp == 3:
            stddraw.setPenColor(stddraw.color.GREEN)
        elif self._hp == 2:
            stddraw.setPenColor(stddraw.color.DARK_GREEN)
        else:
            stddraw.setPenColor(stddraw.color.GRAY)

        # Draw filled rectangle (lower-left corner based)
        left = self._x - BUNKER_WIDTH / 2
        bottom = self._y - BUNKER_HEIGHT / 2
        stddraw.filledRectangle(left, bottom, BUNKER_WIDTH, BUNKER_HEIGHT)

        # White outline
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setPenRadius(0.001)
        stddraw.rectangle(left, bottom, BUNKER_WIDTH, BUNKER_HEIGHT)

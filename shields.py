"""
shields.py - Defensive shield that absorbs missiles and bombs.
Extension: Shields that degrade visually when hit.
Author: [Your Name]
"""

import stddraw  # type: ignore
from game_object import GameObject
from constants import SHIELD_WIDTH, SHIELD_HEIGHT, SHIELD_MAX_HP


class Shield(GameObject):
    """A defensive shield that blocks projectiles until destroyed."""

    # Author: [Your Name]
    def __init__(self, x: float, y: float):
        """Create a shield centred at (x, y) with full hit points."""
        super().__init__(x, y)
        self._hp = SHIELD_MAX_HP

    # Author: [Your Name]
    def hit(self):
        """Reduce hit points by one when struck by a projectile."""
        self._hp -= 1

    # Author: [Your Name]
    def is_destroyed(self) -> bool:
        """Return True if the shield has no hit points left."""
        return self._hp <= 0

    # Author: [Your Name]
    def get_hp(self) -> int:
        """Return remaining hit points."""
        return self._hp

    # Author: [Your Name]
    def check_hit(self, px: float, py: float) -> bool:
        """Check if the point (px, py) is inside this shield's rectangle."""
        if self.is_destroyed():
            return False
        half_w = SHIELD_WIDTH / 2
        half_h = SHIELD_HEIGHT / 2
        in_x = (self.x - half_w) <= px <= (self.x + half_w)
        in_y = (self.y - half_h) <= py <= (self.y + half_h)
        return in_x and in_y

    # Author: [Your Name]
    def draw(self):
        """Draw the shield. Colour darkens as hit points decrease."""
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
        left = self.x - SHIELD_WIDTH / 2
        bottom = self.y - SHIELD_HEIGHT / 2
        stddraw.filledRectangle(left, bottom, SHIELD_WIDTH, SHIELD_HEIGHT)

        # White outline
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setPenRadius(0.001)
        stddraw.rectangle(left, bottom, SHIELD_WIDTH, SHIELD_HEIGHT)

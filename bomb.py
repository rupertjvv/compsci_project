"""
bomb.py - Bomb dropped by enemies toward the shooter.
Extension: Enemy counterattack feature.
Author: [Your Name]
"""

import stddraw  # type: ignore
from game_object import GameObject
from constants import BOMB_SPEED, BOMB_RADIUS


class Bomb(GameObject):
    """A bomb dropped by an enemy, falling straight down."""

    # Author: [Your Name]
    def __init__(self, x: float, y: float):
        """Create a bomb at position (x, y)."""
        super().__init__(x, y)
        self._active = True

    # Author: [Your Name]
    def update(self):
        """Move the bomb downward each frame."""
        self._y -= BOMB_SPEED

    # Author: [Your Name]
    def is_on_screen(self) -> bool:
        """Return True if the bomb has not fallen off the bottom."""
        return self._y > 0

    # Author: [Your Name]
    def is_active(self) -> bool:
        """Return True if the bomb is still in play."""
        return self._active and self.is_on_screen()

    # Author: [Your Name]
    def deactivate(self):
        """Remove the bomb from play (it hit something)."""
        self._active = False

    # Author: [Your Name]
    def draw(self):
        """Draw the bomb as a small red circle."""
        if not self.is_active():
            return
        stddraw.setPenColor(stddraw.color.RED)
        stddraw.filledCircle(self._x, self._y, BOMB_RADIUS)

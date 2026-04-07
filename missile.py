"""
missile.py - Projectile fired from the shooter's turret.
Travels in a straight line at the angle the turret was pointing.
Author: [Your Name]
"""

import math
import stddraw  # type: ignore
from game_object import GameObject
from constants import MISSILE_SPEED, MISSILE_RADIUS


class Missile(GameObject):
    """A missile fired by the shooter."""

    # Author: [Your Name]
    def __init__(self, x: float, y: float, angle: float):
        """Create a missile at (x, y) heading at the given angle (degrees).
        The angle is measured from the positive x-axis.
        """
        super().__init__(x, y)
        rad = math.radians(angle)
        self._vx = MISSILE_SPEED * math.cos(rad)
        self._vy = MISSILE_SPEED * math.sin(rad)
        self._active = True

    # Author: [Your Name]
    def update(self):
        """Move the missile one step along its trajectory."""
        self._x += self._vx
        self._y += self._vy

    # Author: [Your Name]
    def is_on_screen(self) -> bool:
        """Return True if the missile is within the visible area."""
        return 0 <= self._x <= 1 and 0 <= self._y <= 1

    # Author: [Your Name]
    def is_active(self) -> bool:
        """Return True if the missile is still in play."""
        return self._active and self.is_on_screen()

    # Author: [Your Name]
    def deactivate(self):
        """Remove the missile from play (it hit something)."""
        self._active = False

    # Author: [Your Name]
    def draw(self):
        """Draw the missile as a small white circle."""
        if not self.is_active():
            return
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.filledCircle(self._x, self._y, MISSILE_RADIUS)

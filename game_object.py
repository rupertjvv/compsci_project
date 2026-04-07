"""
game_object.py - Base class for all game entities.
Provides shared position tracking inherited by Shooter, Enemy, Missile, etc.
Author: [Your Name]
"""


class GameObject:
    """Base class for all objects that have a position on screen."""

    # Author: [Your Name]
    def __init__(self, x: float, y: float):
        """Create a game object at position (x, y)."""
        self._x = x
        self._y = y

    # Author: [Your Name]
    def get_x(self) -> float:
        """Return the x coordinate."""
        return self._x

    # Author: [Your Name]
    def get_y(self) -> float:
        """Return the y coordinate."""
        return self._y

    # Author: [Your Name]
    def update(self):
        """Update the object each frame. Override in subclasses."""
        pass

    # Author: [Your Name]
    def draw(self):
        """Draw the object on screen. Override in subclasses."""
        pass

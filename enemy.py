"""
enemy.py - Individual enemy in the invasion grid.
Each enemy has a colour, score value, and alive/dead state.
Author: [Your Name]
"""

import stddraw  # type: ignore
from game_object import GameObject
from constants import ENEMY_RADIUS


class Enemy(GameObject):
    """A single alien enemy."""

    # Author: [Your Name]
    def __init__(self, base_x: float, base_y: float, color, score_value: int):
        """Create an enemy at grid position (base_x, base_y).
        color     -- stddraw colour for this enemy
        score_value -- points awarded when destroyed
        """
        super().__init__(base_x, base_y)
        self._base_x = base_x
        self._base_y = base_y
        self._color = color
        self._score = score_value
        self._alive = True

    # Author: [Your Name]
    def get_base_x(self) -> float:
        """Return the original grid x position."""
        return self._base_x

    # Author: Rupert van Vuuren
    def get_base_y(self) -> float:
        """Return the original grid y position."""
        return self._base_y

    # Author: [Your Name]
    def get_score(self) -> int:
        """Return the score awarded for destroying this enemy."""
        return self._score

    # Author: [Your Name]
    def is_alive(self) -> bool:
        """Return True if the enemy has not been destroyed."""
        return self._alive

    # Author: [Your Name]
    def destroy(self):
        """Mark this enemy as destroyed."""
        self._alive = False

    # Author: [Your Name]
    def set_position(self, x: float, y: float):
        """Update actual screen position (called by EnemyFormation)."""
        self._x = x
        self._y = y

    # Author: [Your Name]
    def draw(self):
        """Draw the enemy as a coloured circle with simple alien face."""
        if not self._alive:
            return

        # Body - filled circle in the enemy's colour
        stddraw.setPenColor(self._color)
        stddraw.filledCircle(self._x, self._y, ENEMY_RADIUS)

        # Outline
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setPenRadius(0.002)
        stddraw.circle(self._x, self._y, ENEMY_RADIUS)

        # Eyes - two small white dots
        eye_dx = ENEMY_RADIUS * 0.35
        eye_dy = ENEMY_RADIUS * 0.15
        eye_r = ENEMY_RADIUS * 0.15
        stddraw.filledCircle(self._x - eye_dx, self._y + eye_dy, eye_r)
        stddraw.filledCircle(self._x + eye_dx, self._y + eye_dy, eye_r)

        # Mouth - small line
        mouth_w = ENEMY_RADIUS * 0.3
        mouth_y = self._y - ENEMY_RADIUS * 0.3
        stddraw.setPenRadius(0.002)
        stddraw.line(self._x - mouth_w, mouth_y,
                     self._x + mouth_w, mouth_y)

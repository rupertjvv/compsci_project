"""
shooter.py - Player-controlled ship at the bottom of the screen.
Handles horizontal movement, turret rotation, and missile firing.
Author: [Your Name]
"""

import math
import stddraw  # type: ignore
from game_object import GameObject
from constants import (SHOOTER_Y, SHOOTER_RADIUS, SHOOTER_SPEED,
                       TURRET_LENGTH, TURRET_ROTATE_SPEED,
                       TURRET_START_ANGLE, TURRET_MIN_ANGLE,
                       TURRET_MAX_ANGLE, RECHARGE_FRAMES)


class Shooter(GameObject):
    """The player's ship with a rotatable turret."""

    # Author: [Your Name]
    def __init__(self):
        """Create a new shooter centred at the bottom of the screen."""
        super().__init__(0.5, SHOOTER_Y)
        self._angle = TURRET_START_ANGLE   # turret angle in degrees
        self._moving = 0                   # -1 left, 0 stop, 1 right
        self._rotating = 0                 # 1 counter-clockwise, -1 clockwise
        self._recharge = 0                 # frames until next shot allowed

    # ---- Movement Controls ----

    # Author: [Your Name]
    def move_left(self):
        """Start moving the shooter to the left."""
        self._moving = -1

    # Author: [Your Name]
    def move_right(self):
        """Start moving the shooter to the right."""
        self._moving = 1

    # Author: [Your Name]
    def stop_moving(self):
        """Stop horizontal movement."""
        self._moving = 0

    # ---- Turret Rotation Controls ----

    # Author: [Your Name]
    def rotate_left(self):
        """Start rotating turret to the left (counter-clockwise)."""
        self._rotating = 1

    # Author: [Your Name]
    def rotate_right(self):
        """Start rotating turret to the right (clockwise)."""
        self._rotating = -1

    # Author: [Your Name]
    def stop_rotating(self):
        """Stop turret rotation."""
        self._rotating = 0

    # ---- Update ----

    # Author: [Your Name]
    def update(self):
        """Update position, turret angle, and recharge each frame."""
        # Horizontal movement
        self._x += self._moving * SHOOTER_SPEED

        # Clamp to screen edges so shooter can't leave
        if self._x < SHOOTER_RADIUS:
            self._x = SHOOTER_RADIUS
        if self._x > 1.0 - SHOOTER_RADIUS:
            self._x = 1.0 - SHOOTER_RADIUS

        # Turret rotation
        self._angle += self._rotating * TURRET_ROTATE_SPEED

        # Clamp angle so turret cannot aim below horizontal
        if self._angle < TURRET_MIN_ANGLE:
            self._angle = TURRET_MIN_ANGLE
        if self._angle > TURRET_MAX_ANGLE:
            self._angle = TURRET_MAX_ANGLE

        # Count down recharge timer
        if self._recharge > 0:
            self._recharge -= 1

    # ---- Shooting ----

    # Author: [Your Name]
    def can_shoot(self) -> bool:
        """Return True if the turret is ready to fire."""
        return self._recharge <= 0

    # Author: [Your Name]
    def shoot(self) -> tuple:
        """Fire a missile. Returns (tip_x, tip_y, angle) for creating it."""
        self._recharge = RECHARGE_FRAMES
        tip_x, tip_y = self._get_turret_tip()
        return tip_x, tip_y, self._angle

    # ---- Helpers ----

    # Author: [Your Name]
    def _get_turret_tip(self) -> tuple:
        """Calculate the (x, y) position of the turret tip."""
        rad = math.radians(self._angle)
        tip_x = self._x + TURRET_LENGTH * math.cos(rad)
        tip_y = self._y + TURRET_LENGTH * math.sin(rad)
        return tip_x, tip_y

    # Author: [Your Name]
    def get_angle(self) -> float:
        """Return the current turret angle in degrees."""
        return self._angle

    # Author: [Your Name]
    def reset_position(self):
        """Reset the shooter to its starting state."""
        self._x = 0.5
        self._angle = TURRET_START_ANGLE
        self._moving = 0
        self._rotating = 0
        self._recharge = 0

    # ---- Drawing ----

    # Author: [Your Name]
    def draw(self):
        """Draw the shooter body and turret."""
        # Body - yellow filled circle
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.filledCircle(self._x, self._y, SHOOTER_RADIUS)

        # Body outline
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setPenRadius(0.002)
        stddraw.circle(self._x, self._y, SHOOTER_RADIUS)

        # Turret - green line from centre to tip
        tip_x, tip_y = self._get_turret_tip()
        stddraw.setPenColor(stddraw.color.GREEN)
        stddraw.setPenRadius(0.005)
        stddraw.line(self._x, self._y, tip_x, tip_y)

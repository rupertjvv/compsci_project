"""
enemy_formation.py - Manages the grid of enemies as a coordinated formation.
Handles movement, descent, collision detection, and bomb dropping.
Author: [Your Name]
"""

import math
import random
import stddraw  # type: ignore
from enemy import Enemy
from bomb import Bomb
from constants import (ENEMY_ROWS, ENEMY_COLS, ENEMY_RADIUS,
                       ENEMY_SPACING_X, ENEMY_SPACING_Y,
                       ENEMY_START_X, ENEMY_START_Y,
                       ENEMY_SPEED_X, ENEMY_DESCENT, GROUND_LEVEL,
                       SHOOTER_RADIUS, MISSILE_RADIUS, BOMB_CHANCE,
                       SCORE_TOP_ROW, SCORE_MID_ROW, SCORE_BOT_ROW)


class EnemyFormation:
    """A formation of enemies that moves together across the screen."""

    # Author: [Your Name]
    def __init__(self, level: int):
        """Create a grid of enemies. Higher levels move faster."""
        self._enemies = []
        self._offset_x = 0.0       # horizontal shift from starting positions
        self._offset_y = 0.0       # vertical shift (negative = downward)
        self._direction = 1        # 1 = moving right, -1 = moving left
        self._base_speed = ENEMY_SPEED_X * (1 + (level - 1) * 0.15)
        self._speed = self._base_speed
        self._bomb_chance = BOMB_CHANCE * (1 + (level - 1) * 0.10)

        # Build the enemy grid: rows x columns
        for row in range(ENEMY_ROWS):
            for col in range(ENEMY_COLS):
                x = ENEMY_START_X + col * ENEMY_SPACING_X
                y = ENEMY_START_Y - row * ENEMY_SPACING_Y

                # Assign colour and score based on row
                if row == 0:
                    enemy_color = stddraw.color.RED
                    score = SCORE_TOP_ROW
                elif row == 1:
                    enemy_color = stddraw.color.ORANGE
                    score = SCORE_MID_ROW
                else:
                    enemy_color = stddraw.color.CYAN
                    score = SCORE_BOT_ROW

                self._enemies.append(Enemy(x, y, enemy_color, score))

    # Author: [Your Name]
    def update(self):
        """Move the formation horizontally, descend at screen edges."""
        # Count alive enemies to scale speed
        alive_count = 0
        total = len(self._enemies)
        for enemy in self._enemies:
            if enemy.is_alive():
                alive_count += 1

        # Speed up as fewer enemies remain (classic Space Invaders feel)
        if alive_count > 0:
            density = alive_count / total
            speed_mult = 1.0 + (1.0 - density) * 0.8
            self._speed = self._base_speed * speed_mult

        # Calculate where formation would be after moving
        next_offset_x = self._offset_x + self._direction * self._speed

        # Check if any alive enemy would go past a screen edge
        hit_wall = False
        for enemy in self._enemies:
            if not enemy.is_alive():
                continue
            next_x = enemy.get_base_x() + next_offset_x
            if next_x + ENEMY_RADIUS > 1.0:
                hit_wall = True
                break
            if next_x - ENEMY_RADIUS < 0.0:
                hit_wall = True
                break

        if hit_wall:
            # Reverse direction and descend one step
            self._direction = self._direction * -1
            self._offset_y -= ENEMY_DESCENT
        else:
            # Normal horizontal movement
            self._offset_x = next_offset_x

        # Update every enemy's actual screen position
        for enemy in self._enemies:
            enemy.set_position(
                enemy.get_base_x() + self._offset_x,
                enemy.get_base_y() + self._offset_y
            )

    # Author: [Your Name]
    def draw(self):
        """Draw all alive enemies in the formation."""
        for enemy in self._enemies:
            enemy.draw()

    # ---- Collision Detection ----

    # Author: [Your Name]
    def check_missile_hit(self, missile) -> int:
        """Check if a missile hits any alive enemy.
        Returns the score value if a hit occurred, 0 otherwise.
        The enemy is destroyed on hit.
        """
        mx = missile.get_x()
        my = missile.get_y()
        for enemy in self._enemies:
            if not enemy.is_alive():
                continue
            dx = mx - enemy.get_x()
            dy = my - enemy.get_y()
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < ENEMY_RADIUS + MISSILE_RADIUS:
                enemy.destroy()
                return enemy.get_score()
        return 0

    # Author: [Your Name]
    def all_dead(self) -> bool:
        """Return True if every enemy has been destroyed."""
        for enemy in self._enemies:
            if enemy.is_alive():
                return False
        return True

    # Author: [Your Name]
    def reached_ground(self) -> bool:
        """Return True if any alive enemy has reached ground level."""
        for enemy in self._enemies:
            if enemy.is_alive() and enemy.get_y() <= GROUND_LEVEL:
                return True
        return False

    # Author: [Your Name]
    def touches_shooter(self, shooter) -> bool:
        """Return True if any alive enemy overlaps with the shooter."""
        sx = shooter.get_x()
        sy = shooter.get_y()
        for enemy in self._enemies:
            if not enemy.is_alive():
                continue
            dx = enemy.get_x() - sx
            dy = enemy.get_y() - sy
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < ENEMY_RADIUS + SHOOTER_RADIUS:
                return True
        return False

    # ---- Bomb Dropping (Extension) ----

    # Author: [Your Name]
    def get_bombs(self) -> list:
        """Randomly drop a bomb from a random alive enemy.
        Returns a list of new Bomb objects (usually 0 or 1).
        """
        bombs = []

        # Collect all alive enemies
        alive = []
        for enemy in self._enemies:
            if enemy.is_alive():
                alive.append(enemy)

        if len(alive) == 0:
            return bombs

        # Small random chance each frame to drop a bomb
        if random.random() < self._bomb_chance:
            idx = random.randint(0, len(alive) - 1)
            chosen = alive[idx]
            bx = chosen.get_x()
            by = chosen.get_y() - ENEMY_RADIUS
            bombs.append(Bomb(bx, by))

        return bombs

"""
enemy_formation.py - Manages the grid of enemies as a group.

It manages the formation by:

 - Building enemy grid
 - moving and descending the formation
 - Checking for missile and shooter collisions
 - dropping bombs

Author: Rupert

"""

import math
import random
import stddraw  # type: ignore
from enemy import Enemy
from elite_enemy import EliteEnemy
from bomb import Bomb
from constants import (ENEMY_ROWS, ENEMY_COLS, ENEMY_RADIUS,
                       ENEMY_SPACING_X, ENEMY_SPACING_Y,
                       ENEMY_START_X, ENEMY_START_Y,
                       ENEMY_SPEED_X, ENEMY_DESCENT, GROUND_LEVEL,
                       SHOOTER_RADIUS, MISSILE_RADIUS, BOMB_CHANCE,
                       SCORE_TOP_ROW, SCORE_MID_ROW, SCORE_BOT_ROW, SCORE_ELITE)


class EnemyFormation:

    # Rupert - Created function, builds the enemy grid, sets speed based on the level (higher levels become hareder)
    def __init__(self, level):
        self.enemies = []
        self.offset_x = 0.0       # how far formation has shifted horizontally
        self.offset_y = 0.0       # how far formation has dropped down
        self.direction = 1        # 1 = moving right, -1 = moving left
        self.base_speed = ENEMY_SPEED_X * (1 + (level - 1) * 0.15)
        self.speed = self.base_speed
        self.bomb_chance = BOMB_CHANCE * (1 + (level - 1) * 0.10) # bombs get dropped more frequently each level

        # build the enemy grid row by row
        for row in range(ENEMY_ROWS):
            for col in range(ENEMY_COLS):
                x = ENEMY_START_X + col * ENEMY_SPACING_X
                y = ENEMY_START_Y - row * ENEMY_SPACING_Y

                # top row is violet and worth the most, bottom rows worth less
                # Rupert - Updated alien colours to violet, cyan and light blue to look more space-like and aesthetic
                # Rupert - Every 3rd level the top row spawns as EliteEnemies (Vutomi's class) worth more points, acts like a boss round
                if row == 0:
                    if level % 3 == 0:
                        new_enemy = EliteEnemy(x, y, stddraw.color.GREEN, SCORE_ELITE)
                    else:
                        new_enemy = Enemy(x, y, stddraw.color.VIOLET, SCORE_TOP_ROW)
                elif row == 1:
                    new_enemy = Enemy(x, y, stddraw.color.CYAN, SCORE_MID_ROW)
                else:
                    new_enemy = Enemy(x, y, stddraw.color.BOOK_LIGHT_BLUE, SCORE_BOT_ROW)

                self.enemies.append(new_enemy)

    # Rupert - Created function, moves formation sideways and drops as it hits the wall
    def update(self):
        # count how many enemies are still alive
        alive_count = 0
        for enemy in self.enemies:
            if enemy.is_alive() == True:
                alive_count = alive_count + 1

        """
        Rupert - Speed scaling
        - As enemies are hit the formation speeds up to increase difficulty
        - remaining is a fraction ie. 0.5 means half the enemies are still alive
        - speed_increase grows as remaining enemies decreases
        - This is added to base speed to keep on increasing speed
        """
        if alive_count > 0:
            remaining = alive_count / len(self.enemies)
            speed_increase = (1.0 - remaining) * 0.8
            self.speed = self.base_speed + (self.base_speed * speed_increase)

        # figure out where the formation would be after moving
        next_offset_x = self.offset_x + self.direction * self.speed

        """
        Rupert - Wall collision test
        - We calculate where each enemy would be ie. next_x and check that first.
        - The screen goes from x = 0.0 (left edge) to x = 1.0 (right edge)
        - Since the enemies have a radius, we add/subtract the ENEMY_radius s.t the edge 
            stays on the screen, not just the centre
        - If any alive enemy is out of bounds:
          - We flip the direction 
          - drop the whole formation by ENEMY_DESCENT
          - DO NOT MOVE horizontally
        - If no enemy would go out of bounds
         - Move formation horizontally
       
        """
        hit_wall = False
        for enemy in self.enemies:
            if enemy.is_alive() == True:
                next_x = enemy.get_base_x() + next_offset_x
                if next_x + ENEMY_RADIUS > 1.0:
                    hit_wall = True
                if next_x - ENEMY_RADIUS < 0.0:
                    hit_wall = True

        if hit_wall == True:
            # flip direction and drop down one step
            self.direction = self.direction * -1
            self.offset_y = self.offset_y - ENEMY_DESCENT
        else:
            # no wall hit, so apply the horizontal move
            self.offset_x = next_offset_x

        """
        Rupert - Position update
        - We store the enemy base positions: (base_x, base_y)
        - We track  how far the  formation has shifted using offset_x and offset_y
        - therefore the actual screen position is just base + offset for every enemy
        - therefore we only need to update two numbers to move the entire formation :)
        """
        for enemy in self.enemies:
            new_x = enemy.get_base_x() + self.offset_x
            new_y = enemy.get_base_y() + self.offset_y
            enemy.set_position(new_x, new_y)

    # Rupert - Created function, draws all alive enemies in the formation
    def draw(self):
        for enemy in self.enemies:
            enemy.draw()

    # Rupert - Created function, checks if a missile hit any alive enemy and returns its score value
    def check_missile_hit(self, missile):
        """
        Rupert - Missile hit detection
        - Same circle collision approach used in game_state.py for bomb vs shooter
        - We use Pythagoras forthe straight-line distance between the
          missile to enemy centre
        - dx is the horizontal gap, dy is the vertical gap
        - therefore distance = sqrt(dx^2 + dy^2)  - DIstance formula
        - Ifdistance is smaller than the two radii added together, the circles
          are overlapping so we count it as a hit
        - We then destroy the enemy and return its score so game_state can add it up
        - If no enemy was hit we return 0 so game_state knows nothing happened
        """
        missile_x = missile.get_x()
        missile_y = missile.get_y()

        for enemy in self.enemies:
            if enemy.is_alive() == True:
                horizontal_gap = missile_x - enemy.get_x()
                vertical_gap = missile_y - enemy.get_y()
                distance = math.sqrt(horizontal_gap * horizontal_gap + vertical_gap * vertical_gap)

                hit = distance < ENEMY_RADIUS + MISSILE_RADIUS
                if hit == True:
                    enemy.destroy()
                    return enemy.get_score()

        # no enemy was hit
        return 0

    # Rupert - Created function, returns true if every enemy in the formation is dead
    def all_dead(self):
        for enemy in self.enemies:
            if enemy.is_alive() == True:
                return False
        return True

    # Rupert - Created function, returns true if any alive enemy has reached the ground
    def reached_ground(self):
        for enemy in self.enemies:
            if enemy.is_alive() == True:
                if enemy.get_y() <= GROUND_LEVEL:
                    return True
        return False

    # Rupert - Created function, returns true if any alive enemy is overlapping the shooter
    # Uses the same Pythagorean circle collision as check_missile_hit and the bomb vs shooter check in game_state.py
    def touches_shooter(self, shooter):
        sx = shooter.get_x()
        sy = shooter.get_y()
        for enemy in self.enemies:
            if enemy.is_alive() == True:
                dx = enemy.get_x() - sx
                dy = enemy.get_y() - sy
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < ENEMY_RADIUS + SHOOTER_RADIUS:
                    return True
        return False

    # Rupert - Created function, randomly picks an alive enemy to drop a bomb each frame
    def get_bombs(self):
        bombs = []

        # collect all alive enemies into a list first
        alive = []
        for enemy in self.enemies:
            if enemy.is_alive() == True:
                alive.append(enemy)

        # no enemies left so return empty
        if len(alive) == 0:
            return bombs

        """
        Rupert - Bomb drop
        - random.random() gives a num between 0.0 and 1.0 each frame
        - If that number is below bomb_chance, a bomb drops this frame
        - So a higher bomb_chance means bombs drop more often
        - We then pick a random alive enemy by choosing a random index
          from the alive list, so any enemy can be the one that fires
        """
        if random.random() < self.bomb_chance:
            idx = random.randint(0, len(alive) - 1)
            chosen = alive[idx]
            bomb_x = chosen.get_x()
            bomb_y = chosen.get_y() - ENEMY_RADIUS
            new_bomb = Bomb(bomb_x, bomb_y)
            bombs.append(new_bomb)

        return bombs

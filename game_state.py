"""
game_state.py - Main game controller for Cosmic Conquistadors.
Manages game states (title, playing, level-up, game over),
updates all objects, draws everything, and handles keyboard input.
Author: [Your Name]
"""

import math
import random
import sys
import stddraw  # type: ignore
from shooter import Shooter
from enemy_formation import EnemyFormation
from missile import Missile
from shields import Shield
from constants import (CANVAS_WIDTH, CANVAS_HEIGHT, FPS_DELAY,
                       STARTING_LIVES, GAME_OVER_DELAY, LEVEL_UP_DELAY,
                       NUM_STARS, NUM_SHIELDS, SHIELD_Y,
                       SHOOTER_RADIUS, BOMB_RADIUS)


class GameState:
    """Controls the entire game: states, updates, drawing, and input."""

    # Author: [Your Name]
    def __init__(self):
        """Set up the game window and initial state."""
        stddraw.setCanvasSize(CANVAS_WIDTH, CANVAS_HEIGHT)
        stddraw.setXscale(0, 1)
        stddraw.setYscale(0, 1)

        # Game state: "title", "playing", "level_up", "game_over"
        self._state = "title"
        self._score = 0
        self._high_score = 0
        self._lives = STARTING_LIVES
        self._level = 1

        # Game objects
        self._shooter = Shooter()
        self._enemies = EnemyFormation(1)
        self._missiles = []
        self._bombs = []
        self._shields = self._create_shields()

        # Visual / timing
        self._stars = self._create_stars()
        self._game_over_timer = 0
        self._level_up_timer = 0
        self._player_won = False
        self._show_help = False
        self._frame = 0

    # ================================================================
    #  Setup helpers
    # ================================================================

    # Author: [Your Name]
    def _create_stars(self) -> list:
        """Generate random star positions for the background."""
        stars = []
        for i in range(NUM_STARS):
            x = random.random()
            y = random.random() * 0.6 + 0.35    # upper part of screen
            brightness = random.random()          # used for visual variety
            stars.append((x, y, brightness))
        return stars

    # Author: [Your Name]
    def _create_shields(self) -> list:
        """Create evenly-spaced shields across the screen."""
        shields = []
        spacing = 1.0 / (NUM_SHIELDS + 1)
        for i in range(NUM_SHIELDS):
            x = spacing * (i + 1)
            shields.append(Shield(x, SHIELD_Y))
        return shields

    # ================================================================
    #  Main game loop
    # ================================================================

    # Author: [Your Name]
    def run(self):
        """Main game loop - runs until the user quits with [X]."""
        while True:
            self._handle_input()

            if self._state == "title":
                self._draw_title()

            elif self._state == "playing":
                if not self._show_help:
                    self._update_playing()
                self._draw_playing()
                if self._show_help:
                    self._draw_help()

            elif self._state == "level_up":
                self._update_level_up()
                self._draw_playing()
                self._draw_level_up_overlay()

            elif self._state == "game_over":
                self._update_game_over()
                self._draw_game_over()

            stddraw.show(FPS_DELAY)
            self._frame += 1

    # ================================================================
    #  Input handling
    # ================================================================

    # Author: [Your Name]
    def _handle_input(self):
        """Process all pending keyboard events."""
        while stddraw.hasNextKeyTyped():
            key = stddraw.nextKeyTyped()

            # Quit key works in every state
            if key == 'x':
                sys.exit()

            if self._state == "title":
                self._handle_title_input(key)
            elif self._state == "playing":
                self._handle_playing_input(key)
            # level_up and game_over ignore input (auto-timed)

    # Author: [Your Name]
    def _handle_title_input(self, key: str):
        """Handle input on the title screen."""
        if key == ' ':
            self._start_game()

    # Author: [Your Name]
    def _handle_playing_input(self, key: str):
        """Handle input during gameplay."""
        # Toggle help overlay
        if key == 'h':
            self._show_help = not self._show_help
            return

        # Ignore game keys while help is visible
        if self._show_help:
            return

        # Movement
        if key == 'a':
            self._shooter.move_left()
        elif key == 'd':
            self._shooter.move_right()
        elif key == 's':
            self._shooter.stop_moving()

        # Turret rotation
        elif key == 'q':
            self._shooter.rotate_left()
        elif key == 'e':
            self._shooter.rotate_right()
        elif key == 'w':
            self._shooter.stop_rotating()

        # Shooting
        elif key == ' ':
            if self._shooter.can_shoot():
                tip_x, tip_y, angle = self._shooter.shoot()
                self._missiles.append(Missile(tip_x, tip_y, angle))

    # ================================================================
    #  State transitions
    # ================================================================

    # Author: [Your Name]
    def _start_game(self):
        """Begin a new game from level 1."""
        self._state = "playing"
        self._score = 0
        self._lives = STARTING_LIVES
        self._level = 1
        self._shooter = Shooter()
        self._enemies = EnemyFormation(self._level)
        self._missiles = []
        self._bombs = []
        self._shields = self._create_shields()
        self._show_help = False

    # Author: [Your Name]
    def _next_level(self):
        """Advance to the next level with harder enemies."""
        self._level += 1
        self._enemies = EnemyFormation(self._level)
        self._missiles = []
        self._bombs = []
        self._shields = self._create_shields()
        self._shooter.reset_position()
        self._state = "playing"

    # Author: [Your Name]
    def _lose_life(self):
        """Handle the shooter being hit by a bomb or enemy."""
        self._lives -= 1
        if self._lives <= 0:
            self._game_over(False)
        else:
            # Continue with remaining lives
            self._shooter.reset_position()
            self._missiles = []
            self._bombs = []

    # Author: [Your Name]
    def _game_over(self, player_won: bool):
        """Transition to the game-over state."""
        self._state = "game_over"
        self._player_won = player_won
        self._game_over_timer = GAME_OVER_DELAY
        # Update high score
        if self._score > self._high_score:
            self._high_score = self._score

    # ================================================================
    #  Game logic updates
    # ================================================================

    # Author: [Your Name]
    def _update_playing(self):
        """Update all game objects and check for collisions."""
        # --- Update positions ---
        self._shooter.update()
        self._enemies.update()

        for m in self._missiles:
            m.update()
        for b in self._bombs:
            b.update()

        # --- Remove off-screen projectiles ---
        active_missiles = []
        for m in self._missiles:
            if m.is_active():
                active_missiles.append(m)
        self._missiles = active_missiles

        active_bombs = []
        for b in self._bombs:
            if b.is_active():
                active_bombs.append(b)
        self._bombs = active_bombs

        # --- Enemies drop bombs ---
        new_bombs = self._enemies.get_bombs()
        for b in new_bombs:
            self._bombs.append(b)

        # --- Missile-Enemy collisions ---
        for m in self._missiles:
            if not m.is_active():
                continue
            hit_score = self._enemies.check_missile_hit(m)
            if hit_score > 0:
                self._score += hit_score
                m.deactivate()

        # --- Projectile-Shield collisions ---
        for shield in self._shields:
            if shield.is_destroyed():
                continue
            for m in self._missiles:
                if m.is_active() and shield.check_hit(m.get_x(), m.get_y()):
                    m.deactivate()
                    shield.hit()
            for b in self._bombs:
                if b.is_active() and shield.check_hit(b.get_x(), b.get_y()):
                    b.deactivate()
                    shield.hit()

        # --- Clean up deactivated projectiles ---
        active_missiles = []
        for m in self._missiles:
            if m.is_active():
                active_missiles.append(m)
        self._missiles = active_missiles

        active_bombs = []
        for b in self._bombs:
            if b.is_active():
                active_bombs.append(b)
        self._bombs = active_bombs

        # --- Bomb hits shooter ---
        for b in self._bombs:
            if not b.is_active():
                continue
            dx = b.get_x() - self._shooter.get_x()
            dy = b.get_y() - self._shooter.get_y()
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < SHOOTER_RADIUS + BOMB_RADIUS:
                self._lose_life()
                return   # stop checking after losing a life

        # --- Enemy touches shooter ---
        if self._enemies.touches_shooter(self._shooter):
            self._game_over(False)
            return

        # --- Enemy reaches ground level ---
        if self._enemies.reached_ground():
            self._game_over(False)
            return

        # --- All enemies destroyed: level up ---
        if self._enemies.all_dead():
            self._state = "level_up"
            self._level_up_timer = LEVEL_UP_DELAY

    # Author: [Your Name]
    def _update_level_up(self):
        """Count down the level-up display timer."""
        self._level_up_timer -= 1
        if self._level_up_timer <= 0:
            self._next_level()

    # Author: [Your Name]
    def _update_game_over(self):
        """Count down the game-over timer, then return to title."""
        self._game_over_timer -= 1
        if self._game_over_timer <= 0:
            self._state = "title"

    # ================================================================
    #  Drawing
    # ================================================================

    # Author: [Your Name]
    def _draw_stars(self):
        """Draw the starfield background."""
        for star in self._stars:
            x, y, brightness = star[0], star[1], star[2]
            if brightness > 0.7:
                stddraw.setPenColor(stddraw.color.WHITE)
                stddraw.setPenRadius(0.002)
            else:
                stddraw.setPenColor(stddraw.color.GRAY)
                stddraw.setPenRadius(0.001)
            stddraw.point(x, y)

    # Author: [Your Name]
    def _draw_hud(self):
        """Draw the heads-up display: score, level, lives."""
        stddraw.setFontSize(14)

        # Score (bottom-left)
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.text(0.08, 0.015, "Score: " + str(self._score))

        # Level (bottom-centre)
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.text(0.5, 0.015, "Level " + str(self._level))

        # Lives label and icons (bottom-right)
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.text(0.84, 0.015, "Lives:")
        stddraw.setPenColor(stddraw.color.YELLOW)
        for i in range(self._lives):
            lx = 0.91 + i * 0.025
            stddraw.filledCircle(lx, 0.015, 0.008)

    # Author: [Your Name]
    def _draw_title(self):
        """Draw the title screen with game instructions."""
        stddraw.clear(stddraw.color.BLACK)
        self._draw_stars()

        # Title
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.setFontSize(34)
        stddraw.text(0.5, 0.82, "COSMIC CONQUISTADORS")

        # Subtitle
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setFontSize(16)
        stddraw.text(0.5, 0.70, "Instructions:")

        # Controls
        stddraw.setFontSize(13)
        stddraw.text(0.5, 0.62, "[A] move left,  [S] stop move,  [D] move right")
        stddraw.text(0.5, 0.56, "[Q] rotate left,  [W] stop rotate,  [E] rotate right")
        stddraw.text(0.5, 0.50, "[Space] to shoot")
        stddraw.text(0.5, 0.44, "[H] for help during game")
        stddraw.text(0.5, 0.38, "[X] to quit")

        # Score key (each row coloured to match the enemies)
        stddraw.setFontSize(13)
        stddraw.setPenColor(stddraw.color.RED)
        stddraw.text(0.5, 0.30, "Red row   = 30 pts")
        stddraw.setPenColor(stddraw.color.ORANGE)
        stddraw.text(0.5, 0.25, "Orange row = 20 pts")
        stddraw.setPenColor(stddraw.color.CYAN)
        stddraw.text(0.5, 0.20, "Cyan row  = 10 pts")

        # Blinking start prompt
        if self._frame % 40 < 25:
            stddraw.setPenColor(stddraw.color.GREEN)
            stddraw.setFontSize(20)
            stddraw.text(0.5, 0.10, "Press SPACE to start")

    # Author: [Your Name]
    def _draw_playing(self):
        """Draw the complete game scene."""
        stddraw.clear(stddraw.color.BLACK)
        self._draw_stars()

        # Shields
        for shield in self._shields:
            shield.draw()

        # Enemies
        self._enemies.draw()

        # Bombs
        for b in self._bombs:
            b.draw()

        # Missiles
        for m in self._missiles:
            m.draw()

        # Shooter
        self._shooter.draw()

        # HUD
        self._draw_hud()

    # Author: [Your Name]
    def _draw_help(self):
        """Draw a help overlay on top of the game."""
        # Dark background box
        stddraw.setPenColor(stddraw.color.BLACK)
        stddraw.filledRectangle(0.12, 0.25, 0.76, 0.45)

        # Border
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setPenRadius(0.002)
        stddraw.rectangle(0.12, 0.25, 0.76, 0.45)

        # Title
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.setFontSize(22)
        stddraw.text(0.5, 0.64, "CONTROLS")

        # Instructions
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setFontSize(13)
        stddraw.text(0.5, 0.56, "[A] Move left    [D] Move right    [S] Stop")
        stddraw.text(0.5, 0.50, "[Q] Rotate left  [E] Rotate right  [W] Stop rotation")
        stddraw.text(0.5, 0.44, "[Space] Shoot     [X] Quit")

        stddraw.text(0.5, 0.36, "Destroy all aliens to advance to the next level!")
        stddraw.text(0.5, 0.31, "Don't let them reach the ground!")

        stddraw.setPenColor(stddraw.color.GREEN)
        stddraw.setFontSize(14)
        stddraw.text(0.5, 0.27, "Press [H] to resume")

    # Author: [Your Name]
    def _draw_level_up_overlay(self):
        """Draw a 'level complete' message over the game."""
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.setFontSize(30)
        stddraw.text(0.5, 0.55, "LEVEL " + str(self._level) + " COMPLETE!")

        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setFontSize(16)
        stddraw.text(0.5, 0.45, "Get ready for level " + str(self._level + 1))

    # Author: [Your Name]
    def _draw_game_over(self):
        """Draw the game-over screen with score summary."""
        stddraw.clear(stddraw.color.BLACK)
        self._draw_stars()

        # Title
        stddraw.setPenColor(stddraw.color.RED)
        stddraw.setFontSize(36)
        stddraw.text(0.5, 0.70, "GAME OVER")

        # Score summary
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setFontSize(18)
        stddraw.text(0.5, 0.55, "Final Score: " + str(self._score))
        stddraw.text(0.5, 0.48, "Level Reached: " + str(self._level))

        # High score
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.setFontSize(18)
        stddraw.text(0.5, 0.38, "High Score: " + str(self._high_score))

        # Auto-restart notice
        stddraw.setPenColor(stddraw.color.GRAY)
        stddraw.setFontSize(13)
        stddraw.text(0.5, 0.25, "Returning to title screen...")

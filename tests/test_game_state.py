"""
test_game_state.py - Tests for GameState, the per-frame controller.

These run whole frames through update_playing() with the real game objects,
so they check how the classes work together. It checks:
 - the starting state and the shield layout
 - scoring and the high score
 - shields blocking bombs and missiles
 - losing lives and game over
 - levelling up
 - many frames in a row, and drawing in every state

Author: Rupert
"""

import unittest

from headless import install_stub

stddraw = install_stub()

from bomb import Bomb
from constants import (BOMB_SPEED, GAME_OVER_DELAY, GROUND_LEVEL,
                       LEVEL_UP_DELAY, NUM_SHIELDS, SHIELD_MAX_HP, SHIELD_Y,
                       STARTING_LIVES)
from game_state import GameState
from missile import Missile


def quiet(game):
    """Stop the enemies bombing, so tests only see the bombs they place."""
    game.enemies.bomb_chance = 0.0
    return game


def playing():
    """A game already in the playing state, with enemy bombing switched off."""
    game = GameState()
    game.start_game()
    return quiet(game)


class TestSetup(unittest.TestCase):

    def test_starts_on_the_title_screen(self):
        game = GameState()
        self.assertEqual(game.state, "title")

    def test_shields_are_evenly_spaced_and_intact(self):
        game = GameState()
        self.assertEqual(len(game.shields), NUM_SHIELDS)

        xs = sorted(s.get_x() for s in game.shields)
        gaps = [round(b - a, 9) for a, b in zip(xs, xs[1:])]
        self.assertTrue(all(g == gaps[0] for g in gaps), msg=str(gaps))

        for s in game.shields:
            self.assertEqual(s.get_hp(), SHIELD_MAX_HP)
            self.assertAlmostEqual(s.get_y(), SHIELD_Y, places=9)

    def test_shields_sit_between_the_enemies_and_the_shooter(self):
        game = GameState()
        self.assertGreater(SHIELD_Y, game.shooter.get_y())
        self.assertLess(SHIELD_Y, min(e.get_base_y() for e in game.enemies.enemies))

    def test_start_game_resets_the_scoreboard(self):
        game = GameState()
        game.score = 900
        game.lives = 1
        game.level = 7

        game.start_game()

        self.assertEqual(game.state, "playing")
        self.assertEqual(game.score, 0)
        self.assertEqual(game.lives, STARTING_LIVES)
        self.assertEqual(game.level, 1)
        self.assertEqual(game.missiles, [])
        self.assertEqual(game.bombs, [])


class TestScoring(unittest.TestCase):

    def test_hitting_an_enemy_adds_its_score(self):
        game = playing()
        target = game.enemies.enemies[0]
        # Park a missile on the enemy. update() moves it first, so aim one
        # frame short along its own velocity.
        missile = Missile(target.get_x(), target.get_y(), 90)
        missile.x -= missile.vx
        missile.y -= missile.vy
        game.missiles.append(missile)

        game.update_playing()

        self.assertEqual(game.score, target.get_score())
        self.assertFalse(target.is_alive())

    def test_a_spent_missile_is_removed(self):
        game = playing()
        target = game.enemies.enemies[0]
        missile = Missile(target.get_x(), target.get_y(), 90)
        missile.x -= missile.vx
        missile.y -= missile.vy
        game.missiles.append(missile)

        game.update_playing()

        self.assertEqual(game.missiles, [])

    def test_missing_scores_nothing(self):
        game = playing()
        game.missiles.append(Missile(0.5, 0.3, 90))
        game.update_playing()
        self.assertEqual(game.score, 0)

    def test_missiles_that_fly_off_screen_are_cleaned_up(self):
        game = playing()
        game.missiles.append(Missile(0.02, 0.5, 170))
        for _ in range(200):
            game.update_playing()
            if not game.missiles:
                break
        self.assertEqual(game.missiles, [])

    def test_high_score_only_moves_when_it_is_beaten(self):
        game = GameState()
        game.high_score = 500

        game.score = 300
        game.game_over()
        self.assertEqual(game.high_score, 500)

        game.score = 700
        game.game_over()
        self.assertEqual(game.high_score, 700)

    def test_high_score_survives_a_restart(self):
        game = playing()
        game.score = 250
        game.game_over()
        game.start_game()
        self.assertEqual(game.score, 0)
        self.assertEqual(game.high_score, 250)


class TestShieldsInPlay(unittest.TestCase):

    def test_a_shield_absorbs_a_bomb(self):
        game = playing()
        shield = game.shields[0]
        bomb = Bomb(shield.get_x(), shield.get_y() + BOMB_SPEED)
        game.bombs.append(bomb)

        game.update_playing()

        self.assertEqual(shield.get_hp(), SHIELD_MAX_HP - 1)
        self.assertEqual(game.bombs, [])

    def test_a_shield_also_blocks_the_players_own_missile(self):
        game = playing()
        shield = game.shields[0]
        missile = Missile(shield.get_x(), shield.get_y(), 90)
        missile.x -= missile.vx
        missile.y -= missile.vy
        game.missiles.append(missile)

        game.update_playing()

        self.assertEqual(shield.get_hp(), SHIELD_MAX_HP - 1)
        self.assertEqual(game.missiles, [])

    def test_a_shield_dies_after_its_hit_points_are_used_up(self):
        game = playing()
        shield = game.shields[0]

        for _ in range(SHIELD_MAX_HP):
            game.bombs.append(Bomb(shield.get_x(), shield.get_y() + BOMB_SPEED))
            game.update_playing()

        self.assertTrue(shield.is_destroyed())

    def test_bombs_pass_through_a_destroyed_shield(self):
        game = playing()
        shield = game.shields[0]
        for _ in range(SHIELD_MAX_HP):
            shield.hit()

        bomb = Bomb(shield.get_x(), shield.get_y() + BOMB_SPEED)
        game.bombs.append(bomb)
        game.update_playing()

        self.assertTrue(bomb.is_active())
        self.assertIn(bomb, game.bombs)


class TestLives(unittest.TestCase):

    def _bomb_the_shooter(self, game):
        game.bombs.append(Bomb(game.shooter.get_x(),
                               game.shooter.get_y() + BOMB_SPEED))
        game.update_playing()

    def test_a_bomb_on_the_shooter_costs_a_life(self):
        game = playing()
        self._bomb_the_shooter(game)
        self.assertEqual(game.lives, STARTING_LIVES - 1)
        self.assertEqual(game.state, "playing")

    def test_losing_a_life_clears_the_screen_and_recentres(self):
        game = playing()
        game.shooter.move_right()
        for _ in range(10):
            game.shooter.update()
        game.missiles.append(Missile(0.5, 0.5, 90))

        self._bomb_the_shooter(game)

        self.assertEqual(game.missiles, [])
        self.assertEqual(game.bombs, [])
        self.assertAlmostEqual(game.shooter.get_x(), 0.5, places=9)

    def test_the_last_life_ends_the_game(self):
        game = playing()
        game.lives = 1
        self._bomb_the_shooter(game)
        self.assertEqual(game.state, "game_over")
        self.assertEqual(game.game_over_timer, GAME_OVER_DELAY)

    def test_an_enemy_reaching_the_shooter_ends_the_game_outright(self):
        # Drop the formation onto the turret. Positions are recomputed from
        # base + offset every frame, so the offset is what has to move.
        game = playing()
        game.lives = STARTING_LIVES
        column = min(game.enemies.enemies,
                     key=lambda e: abs(e.get_base_x() - game.shooter.get_x()))
        game.enemies.offset_y = game.shooter.get_y() - column.get_base_y()

        game.update_playing()

        # Contact costs the game outright, not just a life.
        self.assertEqual(game.state, "game_over")
        self.assertEqual(game.lives, STARTING_LIVES)

    def test_enemies_reaching_the_ground_ends_the_game(self):
        game = playing()
        # Leave one enemy alive well away from the turret, so this is the
        # ground check firing and not the shooter-contact check.
        survivor = min(game.enemies.enemies, key=lambda e: e.get_base_x())
        for e in game.enemies.enemies:
            if e is not survivor:
                e.destroy()
        game.enemies.offset_y = (GROUND_LEVEL - 0.01) - survivor.get_base_y()

        game.update_playing()

        self.assertEqual(game.state, "game_over")


class TestLevelProgression(unittest.TestCase):

    def test_clearing_the_formation_starts_the_level_up_countdown(self):
        game = playing()
        for e in game.enemies.enemies:
            e.destroy()

        game.update_playing()

        self.assertEqual(game.state, "level_up")
        self.assertEqual(game.level_up_timer, LEVEL_UP_DELAY)

    def test_the_countdown_advances_the_level(self):
        game = playing()
        for e in game.enemies.enemies:
            e.destroy()
        game.update_playing()

        for _ in range(LEVEL_UP_DELAY):
            game.update_level_up()

        self.assertEqual(game.state, "playing")
        self.assertEqual(game.level, 2)

    def test_a_new_level_restores_the_shields_and_the_formation(self):
        game = playing()
        game.shields[0].hit()
        for e in game.enemies.enemies:
            e.destroy()

        game.next_level()

        self.assertTrue(all(s.get_hp() == SHIELD_MAX_HP for s in game.shields))
        self.assertTrue(all(e.is_alive() for e in game.enemies.enemies))
        self.assertEqual(game.missiles, [])
        self.assertEqual(game.bombs, [])

    def test_score_and_lives_carry_across_levels(self):
        game = playing()
        game.score = 420
        game.lives = 2

        game.next_level()

        self.assertEqual(game.score, 420)
        self.assertEqual(game.lives, 2)

    def test_game_over_restarts_after_its_delay(self):
        game = playing()
        game.game_over()

        for _ in range(GAME_OVER_DELAY):
            game.update_game_over()

        self.assertEqual(game.state, "playing")
        self.assertEqual(game.level, 1)
        self.assertEqual(game.lives, STARTING_LIVES)


class TestFrameStability(unittest.TestCase):

    def test_many_idle_frames_do_not_crash_or_leak_projectiles(self):
        # Nothing is firing, so the only things on screen are enemy bombs,
        # which must all eventually clear themselves off the bottom.
        game = GameState()
        game.start_game()

        for _ in range(400):
            if game.state != "playing":
                break
            game.update_playing()

        for bomb in game.bombs:
            self.assertTrue(bomb.is_active())

    def test_a_full_frame_can_be_drawn_in_every_state(self):
        game = GameState()
        for state, draw in (("title", game.draw_title),
                            ("playing", game.draw_playing),
                            ("game_over", game.draw_game_over)):
            game.state = state
            stddraw.reset()
            draw()
            self.assertGreater(len(stddraw.calls), 0, msg=state)


if __name__ == "__main__":
    unittest.main()

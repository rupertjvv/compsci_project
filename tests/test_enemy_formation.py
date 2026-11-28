"""
test_enemy_formation.py - Tests for the enemy grid.

It checks:
 - the grid layout and scoring tiers
 - elite rounds every third level
 - movement, wall bouncing and speeding up
 - missile and shooter collisions
 - when a level ends
 - bombing

Author: Rupert
"""

import random
import unittest

from headless import install_stub

stddraw = install_stub()

from constants import (ELITE_ENEMY_HEALTH, ENEMY_COLS, ENEMY_DESCENT,
                       ENEMY_RADIUS, ENEMY_ROWS, ENEMY_SPACING_X,
                       ENEMY_SPACING_Y, ENEMY_SPEED_X, ENEMY_START_X,
                       ENEMY_START_Y, GROUND_LEVEL, MISSILE_RADIUS,
                       SCORE_BOT_ROW, SCORE_ELITE, SCORE_MID_ROW,
                       SCORE_TOP_ROW, SHOOTER_RADIUS)
from elite_enemy import EliteEnemy
from enemy import Enemy
from enemy_formation import EnemyFormation
from missile import Missile


class FakePoint:
    """Minimal stand-in for anything with get_x/get_y (missile, shooter)."""

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def get_x(self):
        return self.x

    def get_y(self):
        return self.y


class TestGridLayout(unittest.TestCase):

    def test_grid_is_fully_populated(self):
        # Guards the regression where ENEMY_ROWS and ENEMY_COLS were left at 1
        # after a debug session, which shipped a game with a single enemy.
        f = EnemyFormation(1)
        self.assertEqual(len(f.enemies), ENEMY_ROWS * ENEMY_COLS)
        self.assertGreater(ENEMY_ROWS, 1)
        self.assertGreater(ENEMY_COLS, 1)

    def test_rows_and_columns_are_evenly_spaced(self):
        f = EnemyFormation(1)
        xs = sorted({round(e.get_base_x(), 6) for e in f.enemies})
        ys = sorted({round(e.get_base_y(), 6) for e in f.enemies}, reverse=True)

        self.assertEqual(len(xs), ENEMY_COLS)
        self.assertEqual(len(ys), ENEMY_ROWS)
        for i, x in enumerate(xs):
            self.assertAlmostEqual(x, ENEMY_START_X + i * ENEMY_SPACING_X, places=6)
        for i, y in enumerate(ys):
            self.assertAlmostEqual(y, ENEMY_START_Y - i * ENEMY_SPACING_Y, places=6)

    def test_whole_grid_starts_on_screen(self):
        f = EnemyFormation(1)
        for e in f.enemies:
            self.assertGreaterEqual(e.get_base_x() - ENEMY_RADIUS, 0.0)
            self.assertLessEqual(e.get_base_x() + ENEMY_RADIUS, 1.0)
            self.assertGreater(e.get_base_y() - ENEMY_RADIUS, GROUND_LEVEL)

    def test_score_decreases_towards_the_bottom_row(self):
        f = EnemyFormation(1)
        top_y = max(e.get_base_y() for e in f.enemies)
        rows = {}
        for e in f.enemies:
            row = round((top_y - e.get_base_y()) / ENEMY_SPACING_Y)
            rows.setdefault(row, set()).add(e.get_score())

        self.assertEqual(rows[0], {SCORE_TOP_ROW})
        self.assertEqual(rows[1], {SCORE_MID_ROW})
        self.assertEqual(rows[2], {SCORE_BOT_ROW})


class TestEliteRounds(unittest.TestCase):

    def test_ordinary_levels_have_no_elites(self):
        for level in (1, 2, 4, 5):
            f = EnemyFormation(level)
            elites = [e for e in f.enemies if isinstance(e, EliteEnemy)]
            self.assertEqual(elites, [], msg="level %s" % level)

    def test_every_third_level_makes_the_top_row_elite(self):
        f = EnemyFormation(3)
        elites = [e for e in f.enemies if isinstance(e, EliteEnemy)]
        self.assertEqual(len(elites), ENEMY_COLS)

        top_y = max(e.get_base_y() for e in f.enemies)
        for e in elites:
            self.assertAlmostEqual(e.get_base_y(), top_y, places=9)
            self.assertEqual(e.get_score(), SCORE_ELITE)

    def test_elite_survives_until_its_health_runs_out(self):
        e = EliteEnemy(0.5, 0.8, None, SCORE_ELITE)
        for _ in range(ELITE_ENEMY_HEALTH - 1):
            e.destroy()
            self.assertTrue(e.is_alive())
        e.destroy()
        self.assertFalse(e.is_alive())

    def test_ordinary_enemy_dies_in_one_hit(self):
        e = Enemy(0.5, 0.8, None, SCORE_TOP_ROW)
        e.destroy()
        self.assertFalse(e.is_alive())


class TestFormationMovement(unittest.TestCase):

    def test_formation_drifts_sideways(self):
        f = EnemyFormation(1)
        start = [e.get_x() for e in f.enemies]
        f.update()
        moved = [e.get_x() for e in f.enemies]
        for before, after in zip(start, moved):
            self.assertGreater(after, before)

    def test_rows_stay_rigid_while_moving(self):
        # Enemies are drawn from base position plus a shared offset, so the
        # gaps between them must never change.
        f = EnemyFormation(1)
        for _ in range(50):
            f.update()
        xs = sorted({round(e.get_x(), 6) for e in f.enemies})
        gaps = [round(b - a, 6) for a, b in zip(xs, xs[1:])]
        self.assertTrue(all(g == gaps[0] for g in gaps), msg=str(gaps))

    def test_hitting_a_wall_reverses_and_descends(self):
        f = EnemyFormation(1)
        start_y = f.enemies[0].get_base_y()

        for _ in range(2000):
            f.update()
            if f.direction == -1:
                break

        self.assertEqual(f.direction, -1)
        self.assertAlmostEqual(f.offset_y, -ENEMY_DESCENT, places=9)
        self.assertLess(f.enemies[0].get_y(), start_y)

    def test_formation_stays_on_screen_across_many_bounces(self):
        f = EnemyFormation(1)
        for _ in range(3000):
            f.update()
            for e in f.enemies:
                if e.is_alive():
                    self.assertGreaterEqual(e.get_x() - ENEMY_RADIUS, -1e-9)
                    self.assertLessEqual(e.get_x() + ENEMY_RADIUS, 1.0 + 1e-9)

    def test_formation_speeds_up_as_enemies_are_killed(self):
        f = EnemyFormation(1)
        f.update()
        full_speed = f.speed

        for e in f.enemies[:-1]:
            e.destroy()
        f.update()

        self.assertGreater(f.speed, full_speed)

    def test_higher_levels_start_faster(self):
        self.assertGreater(EnemyFormation(4).base_speed, EnemyFormation(1).base_speed)
        self.assertAlmostEqual(EnemyFormation(1).base_speed, ENEMY_SPEED_X, places=9)


class TestCollisions(unittest.TestCase):

    def test_missile_on_target_scores_and_kills(self):
        f = EnemyFormation(1)
        target = f.enemies[0]
        missile = FakePoint(target.get_x(), target.get_y())

        score = f.check_missile_hit(missile)

        self.assertEqual(score, target.get_score())
        self.assertFalse(target.is_alive())

    def test_missile_that_misses_scores_nothing(self):
        f = EnemyFormation(1)
        missile = FakePoint(0.95, 0.05)
        self.assertEqual(f.check_missile_hit(missile), 0)
        self.assertTrue(all(e.is_alive() for e in f.enemies))

    def test_a_grazing_missile_still_counts(self):
        f = EnemyFormation(1)
        target = f.enemies[0]
        # Just inside the sum of the two radii.
        missile = FakePoint(target.get_x() + ENEMY_RADIUS + MISSILE_RADIUS - 1e-6,
                            target.get_y())
        self.assertGreater(f.check_missile_hit(missile), 0)

    def test_a_missile_just_outside_the_radii_misses(self):
        f = EnemyFormation(1)
        target = f.enemies[0]
        missile = FakePoint(target.get_x() + ENEMY_RADIUS + MISSILE_RADIUS + 1e-6,
                            target.get_y())
        self.assertEqual(f.check_missile_hit(missile), 0)

    def test_one_missile_kills_at_most_one_enemy(self):
        f = EnemyFormation(1)
        missile = FakePoint(f.enemies[0].get_x(), f.enemies[0].get_y())
        f.check_missile_hit(missile)
        alive = [e for e in f.enemies if e.is_alive()]
        self.assertEqual(len(alive), ENEMY_ROWS * ENEMY_COLS - 1)

    def test_dead_enemies_cannot_be_hit_again(self):
        f = EnemyFormation(1)
        target = f.enemies[0]
        missile = FakePoint(target.get_x(), target.get_y())
        f.check_missile_hit(missile)
        self.assertEqual(f.check_missile_hit(missile), 0)

    def test_elite_takes_three_missiles_and_only_scores_on_the_last(self):
        f = EnemyFormation(3)
        target = f.enemies[0]
        self.assertIsInstance(target, EliteEnemy)
        missile = FakePoint(target.get_x(), target.get_y())

        total = 0
        for _ in range(ELITE_ENEMY_HEALTH):
            total += f.check_missile_hit(missile)

        self.assertFalse(target.is_alive())
        self.assertEqual(total, SCORE_ELITE * ELITE_ENEMY_HEALTH)

    def test_touching_the_shooter_is_detected(self):
        f = EnemyFormation(1)
        target = f.enemies[0]
        shooter = FakePoint(target.get_x(), target.get_y())
        self.assertTrue(f.touches_shooter(shooter))

    def test_distant_shooter_is_not_touched(self):
        f = EnemyFormation(1)
        self.assertFalse(f.touches_shooter(FakePoint(0.5, 0.0)))

    def test_dead_enemies_cannot_touch_the_shooter(self):
        f = EnemyFormation(1)
        target = f.enemies[0]
        shooter = FakePoint(target.get_x(), target.get_y())
        target.destroy()
        self.assertFalse(f.touches_shooter(shooter))

    def test_shooter_contact_uses_both_radii(self):
        f = EnemyFormation(1)
        # Probe off the right-hand column, so the near miss does not land
        # inside the next enemy along instead.
        target = max(f.enemies, key=lambda e: e.get_x())
        gap = ENEMY_RADIUS + SHOOTER_RADIUS
        self.assertTrue(f.touches_shooter(
            FakePoint(target.get_x() + gap - 1e-6, target.get_y())))
        self.assertFalse(f.touches_shooter(
            FakePoint(target.get_x() + gap + 1e-6, target.get_y())))


class TestLevelEndConditions(unittest.TestCase):

    def test_a_fresh_formation_is_not_finished(self):
        f = EnemyFormation(1)
        self.assertFalse(f.all_dead())
        self.assertFalse(f.reached_ground())

    def test_all_dead_once_every_enemy_is_destroyed(self):
        f = EnemyFormation(1)
        for e in f.enemies:
            e.destroy()
        self.assertTrue(f.all_dead())

    def test_one_survivor_is_enough_to_continue(self):
        f = EnemyFormation(1)
        for e in f.enemies[1:]:
            e.destroy()
        self.assertFalse(f.all_dead())

    def test_reached_ground_when_the_formation_descends_far_enough(self):
        f = EnemyFormation(1)
        f.enemies[0].set_position(0.5, GROUND_LEVEL - 0.001)
        self.assertTrue(f.reached_ground())

    def test_a_dead_enemy_on_the_ground_does_not_end_the_game(self):
        f = EnemyFormation(1)
        f.enemies[0].set_position(0.5, GROUND_LEVEL - 0.001)
        f.enemies[0].destroy()
        self.assertFalse(f.reached_ground())


class TestBombing(unittest.TestCase):

    def test_bombs_drop_from_an_alive_enemy(self):
        random.seed(1)
        f = EnemyFormation(1)
        f.bomb_chance = 1.0  # force a drop this frame

        bombs = f.get_bombs()

        self.assertEqual(len(bombs), 1)
        origins = {(round(e.get_x(), 6), round(e.get_y() - ENEMY_RADIUS, 6))
                   for e in f.enemies if e.is_alive()}
        self.assertIn((round(bombs[0].get_x(), 6), round(bombs[0].get_y(), 6)),
                      origins)

    def test_no_bombs_when_the_chance_is_zero(self):
        f = EnemyFormation(1)
        f.bomb_chance = 0.0
        self.assertEqual(f.get_bombs(), [])

    def test_a_wiped_out_formation_stops_bombing(self):
        f = EnemyFormation(1)
        f.bomb_chance = 1.0
        for e in f.enemies:
            e.destroy()
        self.assertEqual(f.get_bombs(), [])

    def test_dead_enemies_never_drop_bombs(self):
        random.seed(7)
        f = EnemyFormation(1)
        f.bomb_chance = 1.0
        survivor = f.enemies[-1]
        for e in f.enemies[:-1]:
            e.destroy()

        for _ in range(20):
            for bomb in f.get_bombs():
                self.assertAlmostEqual(bomb.get_x(), survivor.get_x(), places=9)

    def test_bomb_rate_rises_with_the_level(self):
        self.assertGreater(EnemyFormation(5).bomb_chance,
                           EnemyFormation(1).bomb_chance)


if __name__ == "__main__":
    unittest.main()

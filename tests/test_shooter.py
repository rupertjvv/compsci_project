"""
test_shooter.py - Tests for the player's turret.

It checks:
 - movement and staying on screen
 - the turret angle limits
 - where the turret tip is
 - the recharge between shots
 - resetting the position

Author: Rupert
"""

import math
import unittest

from headless import install_stub

stddraw = install_stub()

from constants import (RECHARGE_FRAMES, SHOOTER_RADIUS, SHOOTER_SPEED,
                       SHOOTER_Y, TURRET_LENGTH, TURRET_MAX_ANGLE,
                       TURRET_MIN_ANGLE, TURRET_ROTATE_SPEED)
from shooter import Shooter


class TestShooterMovement(unittest.TestCase):

    def test_starts_centred_and_pointing_up(self):
        s = Shooter()
        self.assertAlmostEqual(s.get_x(), 0.5, places=9)
        self.assertAlmostEqual(s.get_y(), SHOOTER_Y, places=9)
        self.assertEqual(s.get_angle(), 90)

    def test_idle_shooter_does_not_move(self):
        s = Shooter()
        for _ in range(10):
            s.update()
        self.assertAlmostEqual(s.get_x(), 0.5, places=9)

    def test_moves_by_one_step_per_frame(self):
        s = Shooter()
        s.move_right()
        s.update()
        self.assertAlmostEqual(s.get_x(), 0.5 + SHOOTER_SPEED, places=9)

    def test_stop_moving_holds_position(self):
        s = Shooter()
        s.move_left()
        s.update()
        x = s.get_x()
        s.stop_moving()
        for _ in range(5):
            s.update()
        self.assertAlmostEqual(s.get_x(), x, places=9)

    def test_clamped_at_the_left_wall(self):
        s = Shooter()
        s.move_left()
        for _ in range(200):
            s.update()
        self.assertAlmostEqual(s.get_x(), SHOOTER_RADIUS, places=9)

    def test_clamped_at_the_right_wall(self):
        s = Shooter()
        s.move_right()
        for _ in range(200):
            s.update()
        self.assertAlmostEqual(s.get_x(), 1.0 - SHOOTER_RADIUS, places=9)

    def test_body_never_leaves_the_canvas(self):
        # Walking into either wall must keep the whole circle on screen.
        for direction in ("left", "right"):
            s = Shooter()
            getattr(s, "move_" + direction)()
            for _ in range(200):
                s.update()
                self.assertGreaterEqual(s.get_x() - SHOOTER_RADIUS, -1e-9)
                self.assertLessEqual(s.get_x() + SHOOTER_RADIUS, 1.0 + 1e-9)


class TestTurretRotation(unittest.TestCase):

    def test_rotates_by_one_step_per_frame(self):
        s = Shooter()
        s.rotate_left()
        s.update()
        self.assertAlmostEqual(s.get_angle(), 90 + TURRET_ROTATE_SPEED, places=9)

    def test_clamped_at_the_upper_limit(self):
        s = Shooter()
        s.rotate_left()
        for _ in range(200):
            s.update()
        self.assertAlmostEqual(s.get_angle(), TURRET_MAX_ANGLE, places=9)

    def test_clamped_at_the_lower_limit(self):
        s = Shooter()
        s.rotate_right()
        for _ in range(200):
            s.update()
        self.assertAlmostEqual(s.get_angle(), TURRET_MIN_ANGLE, places=9)

    def test_turret_never_points_below_horizontal(self):
        # Below the limits the turret would fire into the floor.
        for direction in ("left", "right"):
            s = Shooter()
            getattr(s, "rotate_" + direction)()
            for _ in range(200):
                s.update()
                self.assertGreaterEqual(s.get_angle(), TURRET_MIN_ANGLE)
                self.assertLessEqual(s.get_angle(), TURRET_MAX_ANGLE)

    def test_stop_rotating_holds_the_angle(self):
        s = Shooter()
        s.rotate_left()
        s.update()
        angle = s.get_angle()
        s.stop_rotating()
        for _ in range(5):
            s.update()
        self.assertAlmostEqual(s.get_angle(), angle, places=9)


class TestTurretTip(unittest.TestCase):

    def test_tip_sits_one_turret_length_from_the_body(self):
        s = Shooter()
        tip_x, tip_y = s.get_turret_tip()
        self.assertAlmostEqual(math.hypot(tip_x - s.get_x(), tip_y - s.get_y()),
                               TURRET_LENGTH, places=9)

    def test_pointing_up_puts_the_tip_directly_above(self):
        s = Shooter()
        tip_x, tip_y = s.get_turret_tip()
        self.assertAlmostEqual(tip_x, 0.5, places=9)
        self.assertAlmostEqual(tip_y, SHOOTER_Y + TURRET_LENGTH, places=9)

    def test_tip_follows_the_body_sideways(self):
        s = Shooter()
        s.move_right()
        s.update()
        tip_x, _ = s.get_turret_tip()
        self.assertAlmostEqual(tip_x, s.get_x(), places=9)


class TestRecharge(unittest.TestCase):

    def test_can_shoot_from_the_start(self):
        self.assertTrue(Shooter().can_shoot())

    def test_shooting_blocks_the_next_shot(self):
        s = Shooter()
        s.shoot()
        self.assertFalse(s.can_shoot())

    def test_recharge_takes_the_configured_number_of_frames(self):
        s = Shooter()
        s.shoot()
        for _ in range(RECHARGE_FRAMES - 1):
            s.update()
            self.assertFalse(s.can_shoot())
        s.update()
        self.assertTrue(s.can_shoot())

    def test_shoot_reports_the_tip_and_angle(self):
        s = Shooter()
        s.rotate_right()
        s.update()
        tip_x, tip_y, angle = s.shoot()
        self.assertEqual((tip_x, tip_y), s.get_turret_tip())
        self.assertEqual(angle, s.get_angle())


class TestReset(unittest.TestCase):

    def test_reset_restores_every_starting_condition(self):
        s = Shooter()
        s.move_right()
        s.rotate_right()
        for _ in range(20):
            s.update()
        s.shoot()

        s.reset_position()

        self.assertAlmostEqual(s.get_x(), 0.5, places=9)
        self.assertEqual(s.get_angle(), 90)
        self.assertTrue(s.can_shoot())
        # And it must actually be stationary, not just repositioned.
        s.update()
        self.assertAlmostEqual(s.get_x(), 0.5, places=9)
        self.assertEqual(s.get_angle(), 90)


if __name__ == "__main__":
    unittest.main()

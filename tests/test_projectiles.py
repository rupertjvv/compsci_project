"""
test_projectiles.py - Tests for the missile and the bomb.

It checks:
 - missile flight along the turret angle and leaving the screen
 - bombs falling and leaving the screen

Author: Rupert
"""

import math
import unittest

from headless import install_stub

stddraw = install_stub()

from bomb import Bomb
from constants import BOMB_RADIUS, BOMB_SPEED, MISSILE_SPEED
from missile import Missile


class TestMissile(unittest.TestCase):

    def test_fired_straight_up_has_no_horizontal_drift(self):
        m = Missile(0.5, 0.1, 90)
        self.assertAlmostEqual(m.vx, 0.0, places=9)
        self.assertAlmostEqual(m.vy, MISSILE_SPEED, places=9)

    def test_angle_is_interpreted_in_degrees_not_radians(self):
        # The constructor takes degrees. If it ever went back to treating the
        # argument as radians, 180 would point almost straight right again.
        m = Missile(0.5, 0.1, 180)
        self.assertAlmostEqual(m.vx, -MISSILE_SPEED, places=9)
        self.assertAlmostEqual(m.vy, 0.0, places=9)

    def test_speed_is_independent_of_angle(self):
        for angle in (10, 45, 90, 135, 170):
            m = Missile(0.5, 0.1, angle)
            speed = math.hypot(m.vx, m.vy)
            self.assertAlmostEqual(speed, MISSILE_SPEED, places=9,
                                   msg="angle %s" % angle)

    def test_update_advances_by_one_frame_of_velocity(self):
        m = Missile(0.5, 0.1, 45)
        vx, vy = m.vx, m.vy
        m.update()
        self.assertAlmostEqual(m.get_x(), 0.5 + vx, places=9)
        self.assertAlmostEqual(m.get_y(), 0.1 + vy, places=9)

    def test_travels_in_a_straight_line(self):
        # No gravity on missiles, so ten frames must equal ten times one frame.
        m = Missile(0.5, 0.1, 60)
        for _ in range(10):
            m.update()
        self.assertAlmostEqual(m.get_x(), 0.5 + 10 * m.vx, places=9)
        self.assertAlmostEqual(m.get_y(), 0.1 + 10 * m.vy, places=9)

    def test_screen_bounds_include_the_edges(self):
        self.assertTrue(Missile(0.0, 0.0, 90).is_on_screen())
        self.assertTrue(Missile(1.0, 1.0, 90).is_on_screen())
        self.assertFalse(Missile(-0.001, 0.5, 90).is_on_screen())
        self.assertFalse(Missile(0.5, 1.001, 90).is_on_screen())

    def test_missile_leaving_the_top_becomes_inactive(self):
        m = Missile(0.5, 0.99, 90)
        self.assertTrue(m.is_active())
        for _ in range(10):
            m.update()
        self.assertFalse(m.is_active())

    def test_deactivate_overrides_being_on_screen(self):
        m = Missile(0.5, 0.5, 90)
        self.assertTrue(m.is_active())
        m.deactivate()
        self.assertFalse(m.is_active())
        self.assertTrue(m.is_on_screen())

    def test_inactive_missile_draws_nothing(self):
        m = Missile(0.5, 0.5, 90)
        m.deactivate()
        stddraw.reset()
        m.draw()
        self.assertEqual(stddraw.calls, [])


class TestBomb(unittest.TestCase):

    def test_falls_downward_at_bomb_speed(self):
        b = Bomb(0.4, 0.8)
        b.update()
        self.assertAlmostEqual(b.get_y(), 0.8 - BOMB_SPEED, places=9)

    def test_does_not_drift_sideways(self):
        b = Bomb(0.4, 0.8)
        for _ in range(20):
            b.update()
        self.assertAlmostEqual(b.get_x(), 0.4, places=9)

    def test_becomes_inactive_at_the_floor(self):
        b = Bomb(0.4, 0.02)
        self.assertTrue(b.is_active())
        for _ in range(10):
            b.update()
        self.assertFalse(b.is_active())

    def test_deactivate_stops_it_even_mid_screen(self):
        b = Bomb(0.4, 0.5)
        b.deactivate()
        self.assertFalse(b.is_active())

    def test_inactive_bomb_draws_nothing(self):
        b = Bomb(0.4, 0.5)
        b.deactivate()
        stddraw.reset()
        b.draw()
        self.assertEqual(stddraw.calls, [])

    def test_active_bomb_draws_a_circle_of_the_right_size(self):
        b = Bomb(0.4, 0.5)
        stddraw.reset()
        b.draw()
        circles = stddraw.called("filledCircle")
        self.assertEqual(len(circles), 1)
        self.assertEqual(circles[0][1], (0.4, 0.5, BOMB_RADIUS))


if __name__ == "__main__":
    unittest.main()

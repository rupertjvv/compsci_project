"""
test_shield.py - Tests for the shields.

It checks:
 - hit points going down until the shield is destroyed
 - the rectangular hit test
 - a destroyed shield absorbing and drawing nothing
 - the colour changing as it takes damage

Author: Rupert
"""

import unittest

from headless import install_stub

stddraw = install_stub()

from constants import SHIELD_HEIGHT, SHIELD_MAX_HP, SHIELD_WIDTH
from shields import Shield


class TestShieldHitPoints(unittest.TestCase):

    def test_starts_at_full_health(self):
        self.assertEqual(Shield(0.5, 0.2).get_hp(), SHIELD_MAX_HP)
        self.assertFalse(Shield(0.5, 0.2).is_destroyed())

    def test_each_hit_costs_exactly_one_point(self):
        s = Shield(0.5, 0.2)
        s.hit()
        self.assertEqual(s.get_hp(), SHIELD_MAX_HP - 1)

    def test_destroyed_only_once_hp_reaches_zero(self):
        s = Shield(0.5, 0.2)
        for _ in range(SHIELD_MAX_HP - 1):
            s.hit()
            self.assertFalse(s.is_destroyed())
        s.hit()
        self.assertTrue(s.is_destroyed())

    def test_stays_destroyed_when_hit_again(self):
        s = Shield(0.5, 0.2)
        for _ in range(SHIELD_MAX_HP + 3):
            s.hit()
        self.assertTrue(s.is_destroyed())


class TestShieldHitTest(unittest.TestCase):

    def setUp(self):
        self.shield = Shield(0.5, 0.2)

    def test_centre_is_a_hit(self):
        self.assertTrue(self.shield.check_hit(0.5, 0.2))

    def test_point_outside_each_edge_is_a_miss(self):
        half_w = SHIELD_WIDTH / 2
        half_h = SHIELD_HEIGHT / 2
        self.assertFalse(self.shield.check_hit(0.5 - half_w - 0.001, 0.2))
        self.assertFalse(self.shield.check_hit(0.5 + half_w + 0.001, 0.2))
        self.assertFalse(self.shield.check_hit(0.5, 0.2 - half_h - 0.001))
        self.assertFalse(self.shield.check_hit(0.5, 0.2 + half_h + 0.001))

    def test_corners_count_as_hits(self):
        # The test is inclusive on all four edges, so the exact corner hits.
        half_w = SHIELD_WIDTH / 2
        half_h = SHIELD_HEIGHT / 2
        for cx in (0.5 - half_w, 0.5 + half_w):
            for cy in (0.2 - half_h, 0.2 + half_h):
                self.assertTrue(self.shield.check_hit(cx, cy),
                                msg="corner (%s, %s)" % (cx, cy))

    def test_destroyed_shield_absorbs_nothing(self):
        # Projectiles must pass straight through a dead shield, otherwise the
        # wreckage keeps soaking up bombs for the rest of the level.
        for _ in range(SHIELD_MAX_HP):
            self.shield.hit()
        self.assertTrue(self.shield.check_hit(0.5, 0.2) is False)

    def test_destroyed_shield_draws_nothing(self):
        for _ in range(SHIELD_MAX_HP):
            self.shield.hit()
        stddraw.reset()
        self.shield.draw()
        self.assertEqual(stddraw.calls, [])

    def test_colour_changes_as_damage_is_taken(self):
        seen = []
        for _ in range(SHIELD_MAX_HP):
            stddraw.reset()
            self.shield.draw()
            colours = stddraw.called("setPenColor")
            seen.append(colours[0][1][0].name)
            self.shield.hit()
        # Yellow while healthy, then orange, then dark red on the last point.
        self.assertEqual(seen[0], "YELLOW")
        self.assertEqual(seen[-2], "ORANGE")
        self.assertEqual(seen[-1], "DARK_RED")


if __name__ == "__main__":
    unittest.main()

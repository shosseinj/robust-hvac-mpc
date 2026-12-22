import unittest
from itertools import product
from study import *


class TubeTests(unittest.TestCase):
    def test_corners(self):
        d, p = profiles()
        u, mid, r, s = plan(23.5, d[:5], p[:5], 0.14)
        for errors in product([-0.14, 0.14], repeat=5):
            t = 23.5
            for k, w in enumerate(errors):
                t = A * t + d[k] - B * u[k] + w
                self.assertLessEqual(abs(t - mid[k]), r[k] + 1e-8)
                self.assertTrue(LOW - s[k] - 1e-8 <= t <= HIGH + s[k] + 1e-8)

    def test_infeasible_comfort_visible(self):
        u, _, _, s = plan(40, [4], [0.1], 0.1)
        self.assertAlmostEqual(u[0], P_MAX)
        self.assertGreater(s[0], 0)

    def test_bounds(self):
        r = simulate(np.full(168, 0.14), 0.14)
        self.assertTrue((r.degree_hours <= r.slack_C + 1e-8).all())

    def test_zero_width(self):
        np.testing.assert_array_equal(plan(23, [2, 2], [0.1, 0.1], 0)[2], 0)


class SensingTests(unittest.TestCase):
    def test_measurement_interval(self):
        from study import plan, A, profiles

        d, price = profiles()
        margin = plan(23.5, d[:8], price[:8], 0, 0.3)[2]
        np.testing.assert_allclose(margin, 0.3 * A ** np.arange(1, 9))

    def test_signed_bias(self):
        from stress import check_case

        for bias in (-0.3, 0.3):
            self.assertLess(check_case(bias, 0.14, 0.14, 0.30)[1], 1e-6)

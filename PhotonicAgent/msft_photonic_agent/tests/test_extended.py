import unittest
import numpy as np
from channel import single_rail_loss
from dispersion import gaussian_width_s, propagate


class DispersionTests(unittest.TestCase):
    def setUp(self):
        self.dt = 0.05e-12
        self.width = 2e-12
        self.t = (np.arange(4096) - 2048) * self.dt
        self.x = np.exp(-0.5 * (self.t / self.width)**2)

    def test_zero_length(self):
        np.testing.assert_allclose(propagate(self.x, self.dt, 0, 3e-25, 8), self.x, atol=1e-13)

    def test_energy(self):
        out = propagate(self.x, self.dt, 10, -3e-25)
        np.testing.assert_allclose(np.vdot(out, out), np.vdot(self.x, self.x), rtol=1e-12)

    def test_width(self):
        out = propagate(self.x, self.dt, 10, 3e-25)
        power = np.abs(out)**2
        rms = np.sqrt(np.sum(self.t**2 * power) / np.sum(power))
        self.assertAlmostEqual(np.sqrt(2)*rms / gaussian_width_s(self.width, 3e-25, 10), 1, places=11)

    def test_attenuation(self):
        out = propagate(self.x, self.dt, 1000, 0, 10)
        self.assertAlmostEqual(np.linalg.norm(out)**2 / np.linalg.norm(self.x)**2, 0.1)

    def test_invalid_spacing(self):
        with self.assertRaises(ValueError):
            propagate(self.x, 0, 10, 0)


class ChannelTests(unittest.TestCase):
    def test_loss_endpoints(self):
        rho = np.diag([0, 1])
        np.testing.assert_allclose(single_rail_loss(rho, 1), rho)
        np.testing.assert_allclose(single_rail_loss(rho, 0), np.diag([1,0]))

    def test_composition(self):
        rho = np.array([[0.5,-0.5j],[0.5j,0.5]])
        np.testing.assert_allclose(single_rail_loss(single_rail_loss(rho, 0.2), 0.7), single_rail_loss(rho, 0.14))

    def test_coherence(self):
        rho = np.full((2,2), 0.5)
        out = single_rail_loss(rho, 0.25)
        self.assertAlmostEqual(out[0,1].real, 0.25)
        self.assertAlmostEqual(np.trace(out).real, 1)

    def test_rejects_nonphysical_states(self):
        for rho in [np.diag([2,-1]), np.eye(2), [[0.5,1],[0,0.5]]]:
            with self.subTest(rho=rho):
                with self.assertRaises(ValueError):
                    single_rail_loss(rho, 0.5)

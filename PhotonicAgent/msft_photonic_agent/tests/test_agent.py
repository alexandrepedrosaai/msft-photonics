import json
import unittest
from pathlib import Path
import numpy as np
from antiresonance import wall_resonance_m
from majorana import kitaev_spectrum
from matrix import inference
from optics import propagation_s, transmission
from pmm import run
from quantum import dark_populations, pure_loss_single_photon
from relativity import longitudinal_doppler, lorentz_factor

class PhysicsTests(unittest.TestCase):
    def test_vacuum_delay(self):
        self.assertAlmostEqual(propagation_s(299_792_458, 1), 1)

    def test_attenuation(self):
        self.assertAlmostEqual(transmission(1000, 10), 0.1)

    def test_wall_harmonics(self):
        self.assertAlmostEqual(wall_resonance_m(1e-6,1.5,1,1), 2*wall_resonance_m(1e-6,1.5,1,2))

    def test_dark_populations(self):
        self.assertEqual(dark_populations(0,2), [1,0,0])
        self.assertAlmostEqual(sum(dark_populations(3,4)), 1)

    def test_pure_loss(self):
        self.assertEqual(pure_loss_single_photon(0), [1,0])
        self.assertEqual(pure_loss_single_photon(1), [0,1])

    def test_kitaev_symmetry_and_zero_modes(self):
        spectrum = kitaev_spectrum(8,1,1,0)
        np.testing.assert_allclose(spectrum, -spectrum[::-1], atol=1e-12)
        self.assertEqual(np.count_nonzero(np.abs(spectrum) < 1e-12),2)

    def test_relativistic_limits(self):
        self.assertEqual(lorentz_factor(0), 1)
        self.assertAlmostEqual(longitudinal_doppler(0.6), 0.5)
        with self.assertRaises(ValueError):
            lorentz_factor(1)

    def test_zero_inference(self):
        np.testing.assert_array_equal(inference(np.zeros((2,2)),np.eye(2)),np.zeros((2,2)))

    def test_integration(self):
        cfg = json.loads((Path(__file__).resolve().parents[1]/"scenario.json").read_text())
        report = run(cfg)
        self.assertLess(report["relative_l2_error"], 0.03)
        links = report["transport"]
        self.assertLess(links["hcf_dnanf_inspired"]["link_completion_s"], links["smf"]["link_completion_s"])
        self.assertGreater(links["hcf_dnanf_inspired"]["unrepeatered_loss_db"], 1000)

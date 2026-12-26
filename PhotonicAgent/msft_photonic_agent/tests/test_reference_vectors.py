import csv
import math
from pathlib import Path
import unittest
import numpy as np
from channel import single_rail_loss
from interferometer import coupler, mach_zehnder, visibility
from relativity import C_M_S
from relativistic_frame import combine_velocities, interval_m2, transform_event

ROOT = Path(__file__).resolve().parents[1]


class QuantumFixtures(unittest.TestCase):
    def test_analytic_loss_table(self):
        with (ROOT/'quantum/single_rail_vectors.csv').open(newline='', encoding='utf-8') as stream:
            vectors = list(csv.DictReader(stream))
        self.assertEqual(len(vectors), 300)
        self.assertEqual(len({v['case_id'] for v in vectors}), len(vectors))
        for row in vectors:
            with self.subTest(case=row['case_id']):
                p = float(row['input_photon'])
                c = complex(float(row['input_coherence_real']), float(row['input_coherence_imag']))
                result = single_rail_loss([[1-p,c],[c.conjugate(),p]], float(row['efficiency']))
                expected = [float(row[k]) for k in ('output_vacuum','output_photon','output_coherence_real','output_coherence_imag')]
                np.testing.assert_allclose([result[0,0].real,result[1,1].real,result[0,1].real,result[0,1].imag], expected, atol=1e-13)
                self.assertAlmostEqual(np.trace(result).real, 1)
                self.assertGreaterEqual(np.linalg.eigvalsh(result)[0], -1e-13)


class InterferometerTests(unittest.TestCase):
    def test_coupler_unitary(self):
        for fraction in (0,0.2,0.5,0.9,1):
            with self.subTest(fraction=fraction):
                matrix = coupler(fraction)
                np.testing.assert_allclose(matrix.conj().T @ matrix, np.eye(2), atol=1e-15)

    def test_balanced_fringe(self):
        for phase in np.linspace(-np.pi, np.pi, 13):
            with self.subTest(phase=phase):
                powers = abs(mach_zehnder(phase)[:,0])**2
                np.testing.assert_allclose(powers, [math.sin(phase/2)**2, math.cos(phase/2)**2], atol=1e-14)

    def test_attenuating_network(self):
        inputs = np.array([1,1j])/math.sqrt(2)
        power = np.linalg.norm(mach_zehnder(0.3, arm_power=(0.4,0.4)) @ inputs)**2
        self.assertAlmostEqual(power, 0.4)
        self.assertAlmostEqual(visibility(0.9,0.1),0.8)

    def test_rejects_nonphysical_fractions(self):
        with self.assertRaises(ValueError):
            mach_zehnder(0, arm_power=(1.2,0.5))
        with self.assertRaises(ValueError):
            visibility(0,0)


class RelativityTests(unittest.TestCase):
    def test_interval_invariant(self):
        for x, t in ((300, 4e-6), (1500, 1e-6), (C_M_S, 1)):
            for beta in (-0.8,-0.25,0.25,0.8):
                xx, tt = transform_event(x,t,beta)
                reference = interval_m2(x,t)
                roundoff = 16*math.ulp(max(x*x,(C_M_S*t)**2,xx*xx,(C_M_S*tt)**2))
                self.assertTrue(math.isclose(interval_m2(xx,tt),reference,rel_tol=1e-13,abs_tol=max(1e-7,roundoff)))

    def test_inverting_boost(self):
        boosted = transform_event(100, 2e-6, 0.7)
        np.testing.assert_allclose(transform_event(*boosted,-0.7),[100,2e-6],rtol=1e-13,atol=1e-18)

    def test_frame_velocities(self):
        self.assertAlmostEqual(combine_velocities(0.8,0.6),0.2/0.52)
        self.assertEqual(combine_velocities(0.6,0.6),0)
        with self.assertRaises(ValueError):
            combine_velocities(1,0.2)

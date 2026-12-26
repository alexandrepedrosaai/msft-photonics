import json
import math
from pathlib import Path
import unittest
from dataclasses import replace
import numpy as np
from photonic_agent.agent import load, run
from photonic_agent.compute import PassiveLayer, Quantized
from photonic_agent.quantum import dark_transfer, kitaev_chain, transduction
from photonic_agent.transport import Route, capillary_screen, microled_array

SCENARIO = Path(__file__).resolve().parents[1] / 'scenarios/hyperscale-15000km.json'

class ModelChecks(unittest.TestCase):
    def setUp(self):
        self.cfg, self.digest = load(SCENARIO)
        self.route = Route(**self.cfg['routes'][0])

    def test_propagation_against_si_formula(self):
        self.assertAlmostEqual(self.route.propagation_ms, 1000 * 15000 / (299792.458 / 1.0003))
        self.assertEqual(self.route.span_count, 150)

    def test_budget_rejects_unusable_span(self):
        with self.assertRaisesRegex(ValueError, 'negative'):
            replace(self.route, attenuation_db_km=1).simulate([(100,80)], 0, 1)

    def test_one_frame_matches_analytical_latency(self):
        test = self.route.simulate([(800,160)], 35, 4)['modeled_makespan_ms']
        expected = self.route.propagation_ms + 149*.005 + .035 + 75*(800+160)/1e8
        self.assertAlmostEqual(test, expected, places=10)

    def test_contention_and_parallelism(self):
        frames = [(20000,10000)]*32
        slow = replace(self.route, lanes=1).simulate(frames, 100, 1)
        rapid = self.route.simulate(frames, 100, 4)
        self.assertGreater(slow['modeled_makespan_ms'], rapid['modeled_makespan_ms'])
        self.assertGreater(rapid['modeled_makespan_ms'], self.route.propagation_ms)

    def test_capillary_derivative(self):
        def profile(w):
            return capillary_screen(w, 17.5, 1.444, .52, .48)
        derivative = (profile(1550.01)['ideal_group_index']-profile(1549.99)['ideal_group_index'])/.02
        expected = derivative*1e15/299792458
        self.assertAlmostEqual(profile(1550)['ideal_dispersion_ps_nm_km'], expected, places=5)

    def test_parallel_microled_budget(self):
        self.assertEqual(microled_array(64,8,-10,6,-20), {'aggregate_raw_gbps':512, 'per_lane_margin_db':4})

    def test_quantization_and_zero_tensor(self):
        values = np.linspace(-3,3,203).reshape(7,29)
        packed = Quantized.encode(values)
        self.assertEqual(packed.bits, (203+8)*8)
        self.assertLessEqual(np.max(np.abs(packed.decode()-values)), packed.scale/2+1e-15)
        np.testing.assert_array_equal(Quantized.encode(np.zeros((2,2))).decode(), np.zeros((2,2)))
        with self.assertRaises(ValueError):
            Quantized.encode([[np.nan]])

    def test_svd_reconstructs_rectangular_linear_layer(self):
        a = np.array([[1.,2.,3.],[-2.,1.,0.]])
        b = np.array([[2.,3.],[1.,-2.],[0.,5.]])
        mesh = PassiveLayer(b, 12)
        np.testing.assert_allclose(mesh.apply(a, 0, np.random.default_rng(9)), a@b, atol=1e-12)
        self.assertLessEqual(max(mesh.mask), 1)

    def test_majorana_sweet_spot(self):
        model = kitaev_chain(10,1,1,0)
        self.assertAlmostEqual(model['lowest_absolute_energy'],0)
        self.assertAlmostEqual(model['next_absolute_energy'],2)
        self.assertAlmostEqual(model['end_site_weight'],1)
        self.assertLess(model['bdg_particle_hole_residual'],1e-12)
        self.assertFalse(kitaev_chain(10,1,1,3)['ideal_bulk_topological_regime'])

    def test_mode_transfer_normalization_and_convergence(self):
        coarse, fine = dark_transfer(35,1,500), dark_transfer(35,1,1000)
        self.assertLess(fine['state_norm_error'],1e-10)
        self.assertGreater(fine['transfer_probability'],.97)
        self.assertAlmostEqual(coarse['transfer_probability'], fine['transfer_probability'], places=5)
        self.assertEqual(dark_transfer(1,0)['transfer_probability'],0)

    def test_quantum_channel_analytic_limits(self):
        for eta in (0,.72,1):
            result = transduction(eta)
            self.assertAlmostEqual(result['plus_state_fidelity'], (1+math.sqrt(eta))/2)
            self.assertLess(result['trace_error'],1e-12)
            self.assertGreaterEqual(result['minimum_density_eigenvalue'],-1e-12)

    def test_full_report_independent_of_thread_count(self):
        reports = [run(self.cfg,self.digest,n) for n in (1,4)]
        self.assertEqual(reports[0],reports[1])
        self.assertLess(reports[0]['inference']['relative_l2_error'], .035)
        self.assertEqual(json.loads(json.dumps(reports[0],allow_nan=False)),reports[0])

    def test_invalid_workers(self):
        with self.assertRaises(ValueError):
            run(self.cfg,self.digest,0)

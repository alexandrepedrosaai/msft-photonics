import unittest
import numpy as np
from numpy.testing import assert_allclose
from photonic_agent.optical.fiber import wall_resonances, slab_transmission, propagate_envelope
from photonic_agent.optical.circuits import coupler, mach_zehnder, ring_through, gaussian_overlap, lane_throughput
from photonic_agent.optical.nlse import strang
from photonic_agent.open_systems.lindblad import evolve
from photonic_agent.open_systems.transduction import occupation, conversion, dark_vector, composite, referred_noise
from photonic_agent.open_systems.topology import chain, diagnostics, majoranas
from photonic_agent.relativity.kinematics import C, boost_x, interval_sq, doppler, dirac, vacuum_floor
from photonic_agent.experiments.reference_bank import input_frame


class PhysicsChecks(unittest.TestCase):
    def test_slab_at_resonance(self):
        a=1.43; theta=1.5; t=750e-9
        wavelength=2*t*np.sqrt(a*a-np.sin(theta)**2)
        self.assertAlmostEqual(float(slab_transmission(wavelength,t,a,1.,theta)),1.)
        values=wall_resonances(t,a,1.,[1,2,3])
        assert_allclose(values[1:]*[2,3],values[0])

    def test_transfer_single_fft_bin(self):
        n,dt,z,b2,b3=64,1e-12,4e3,1e-26,1e-39
        a=np.exp(2j*np.pi*3*np.arange(n)/n)
        w=2*np.pi*3/(n*dt)
        expected=a*np.exp(1j*z*(b2*w*w/2+b3*w**3/6))*10**(-.4*4/20)
        assert_allclose(propagate_envelope(a,dt,z,b2,b3,.4),expected,atol=1e-13)

    def test_passive_coupler_and_switch(self):
        b=coupler(.19,.7)
        assert_allclose(b.conj().T@b,np.eye(2),atol=1e-14)
        assert_allclose(abs(mach_zehnder(np.pi))**2,[[0,1],[1,0]],atol=1e-14)

    def test_ring_critical_coupling(self):
        self.assertAlmostEqual(abs(ring_through(0.,.8,.8)),0.)
        assert_allclose(abs(ring_through(np.linspace(0,6,32),.8,1.)),1.)

    def test_packaging_and_lanes(self):
        self.assertAlmostEqual(gaussian_overlap(4e-6,4e-6,4e-6),np.exp(-1))
        self.assertEqual(lane_throughput([10e9,20e9],[True,False],.75,.8),6e9)

    def test_nlse_plane_wave_phase(self):
        a=np.exp(2j*np.pi*np.arange(32)/32)
        result=strang(a,[1/32],.006,7,mass=2.,cubic=.3,potential=.7)
        assert_allclose(result,a*np.exp(-1j*.042*(np.pi**2+1)),atol=1e-13)

    def test_lindblad_amplitude_damping(self):
        p=np.exp(-2*.75)
        rho=evolve(np.array([[.5,.5],[.5,.5]]),np.zeros((2,2)),[np.array([[0,2**.5],[0,0]])],.75)
        assert_allclose(rho,[[1-.5*p,.5*p**.5],[.5*p**.5,.5*p]],atol=1e-13)
        self.assertGreaterEqual(np.linalg.eigvalsh(rho)[0],0)

    def test_transduction_checks(self):
        self.assertEqual(occupation(5e9,0),0)
        self.assertGreater(occupation(5e9,.3),occupation(5e9,.1))
        self.assertEqual(conversion(1,1,1),1)
        self.assertAlmostEqual(referred_noise(.5,.2,.25),.1)
        self.assertAlmostEqual(composite(.2,.8,.7,.5,.1),.0504)
        assert_allclose(np.array([[0,2,0],[2,0,7],[0,7,0]])@dark_vector(2,7),0,atol=1e-13)

    def test_majorana_edge_limit(self):
        a=chain(12,1.,1.,0.)
        assert_allclose(a,-a.T)
        d=diagnostics(12,1.,1.,0.)
        self.assertAlmostEqual(d['min_abs_energy'],0.)
        self.assertAlmostEqual(d['mean_boundary_weight'],1.)

    def test_clifford_algebra(self):
        ops=list(majoranas(3))
        for i,a in enumerate(ops):
            for j,b in enumerate(ops):
                assert_allclose(a@b+b@a,2*(i==j)*np.eye(8))

    def test_lorentz_invariants(self):
        p=np.array([5.,2.,1.,0.])
        self.assertAlmostEqual(interval_sq(boost_x(p,.42)),interval_sq(p))
        assert_allclose(boost_x(boost_x(p,.42),-.42),p)
        self.assertAlmostEqual(doppler(10,.6),5.)
        self.assertAlmostEqual(vacuum_floor(15000e3),.05003461427972281)

    def test_dirac_dispersion(self):
        p=np.array([1.,-2.,3.])*1e-22; m=9.1e-31
        h=dirac(p,m); e=np.sqrt(np.dot(p,p)*C*C+(m*C*C)**2)
        assert_allclose(np.linalg.eigvalsh(h)/e,[-1,-1,1,1])

    def test_reference_frame(self):
        a=input_frame(1)
        self.assertAlmostEqual(float(np.mean(abs(a)**2)),1.)
        self.assertFalse(np.array_equal(a,input_frame(2)))

    def test_invalid_inputs(self):
        for fn in (lambda: boost_x([1,1,0,0],1.),lambda: wall_resonances(1,1.5,1,[0]),lambda: evolve(np.eye(2),np.eye(2),[],1)):
            with self.assertRaises(ValueError):
                fn()

"""Coherent building blocks and packaged link power, in SI units where applicable."""
import numpy as np


def coupler(power_cross, phase_rad=0.):
    if not 0 <= power_cross <= 1 or not np.isfinite(phase_rad):
        raise ValueError('Invalid coupler parameters')
    a, b = np.sqrt(1-power_cross), np.sqrt(power_cross)
    return np.array([[a,1j*b*np.exp(1j*phase_rad)],[1j*b*np.exp(-1j*phase_rad),a]])


def mach_zehnder(phase_rad, arm_loss_db=(0.,0.)):
    loss = np.asarray(arm_loss_db, float)
    if loss.shape != (2,) or np.any(loss < 0) or not np.isfinite(loss).all() or not np.isfinite(phase_rad):
        raise ValueError('Expected finite phase and two nonnegative arm losses')
    b = coupler(.5)
    return b.conj().T @ np.diag(10**(-loss/20)*np.exp(1j*np.array([phase_rad,0.]))) @ b


def ring_through(phase_rad, self_coupling, roundtrip_amplitude):
    a, r = roundtrip_amplitude, self_coupling
    if not 0 <= a <= 1 or not 0 <= r < 1 or not np.isfinite(phase_rad).all():
        raise ValueError('Expected 0 <= a <= 1 and 0 <= r < 1')
    u = a*np.exp(-1j*np.asarray(phase_rad))
    return (r-u)/(1-r*u)


def gaussian_overlap(waist_a_m,waist_b_m,offset_m=0.):
    """Power transfer for circular Gaussian modes, ignoring curvature and tilt."""
    if not np.isfinite([waist_a_m,waist_b_m,offset_m]).all() or min(waist_a_m,waist_b_m) <= 0:
        raise ValueError('Positive, finite beam waists required')
    a,b = waist_a_m,waist_b_m
    return (2*a*b/(a*a+b*b))**2*np.exp(-2*offset_m**2/(a*a+b*b))


def lane_throughput(raw_bps, active, coding_fraction, duty_cycle):
    rates = np.asarray(raw_bps,float)
    if rates.ndim != 1 or not np.isfinite(rates).all() or np.any(rates < 0):
        raise ValueError('Provide finite, nonnegative rates')
    mask = np.asarray(active)
    if mask.dtype != bool or mask.shape != rates.shape or not 0 <= coding_fraction <= 1 or not 0 <= duty_cycle <= 1:
        raise ValueError('Invalid lane mask or efficiencies')
    return float(rates[mask].sum()*coding_fraction*duty_cycle)

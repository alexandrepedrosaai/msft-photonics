"""Scalar envelope and antiresonant screening; not a DNANF full-vector solver."""
import numpy as np


def wall_resonances(thickness_m, n_wall, n_core, orders):
    """Planar-wall wavelengths in meters: 2 t sqrt(n_wall²-n_core²)/m."""
    m = np.asarray(orders, dtype=float)
    if not np.isfinite([thickness_m,n_wall,n_core]).all() or not thickness_m > 0 or not n_wall > n_core > 0:
        raise ValueError('Positive thickness and n_wall > n_core > 0 required')
    if not np.isfinite(m).all() or np.any(m < 1) or np.any(m != np.floor(m)):
        raise ValueError('Mode orders must be positive integers')
    return 2*thickness_m*np.sqrt(n_wall*n_wall-n_core*n_core)/m


def slab_transmission(wavelength_m, thickness_m, n_wall=1.45, n_core=1.0, angle_rad=1.50):
    """TE plane-wave power transmission through a symmetric core/wall/core slab.

    This is a geometry-screening proxy, not a prediction of confinement loss.
    Angle is from the slab normal.
    """
    w = np.asarray(wavelength_m, dtype=float)
    if not np.isfinite(w).all() or np.any(w <= 0) or not 0 <= angle_rad < np.pi/2:
        raise ValueError('Positive wavelengths and angle below grazing required')
    wall_resonances(thickness_m,n_wall,n_core,[1])
    a = n_core*np.cos(angle_rad)
    b = np.sqrt(n_wall*n_wall-(n_core*np.sin(angle_rad))**2)
    r = ((a-b)/(a+b))**2
    phase = 2*np.pi*b*thickness_m/w
    return 1/(1+4*r/(1-r)**2*np.sin(phase)**2)


def propagate_envelope(field, dt_s, length_m, beta2_s2_m, beta3_s3_m=0., loss_db_km=0.):
    """Periodic FFT grid in retarded time; phase convention exp(+i beta L)."""
    a = np.asarray(field, complex)
    if a.ndim != 1 or a.size < 2 or not np.isfinite(a).all():
        raise ValueError('Expected a finite vector with two or more samples')
    if not np.isfinite([dt_s,length_m,beta2_s2_m,beta3_s3_m,loss_db_km]).all() or dt_s <= 0 or min(length_m,loss_db_km) < 0:
        raise ValueError('Invalid grid or fiber parameters')
    w = 2*np.pi*np.fft.fftfreq(a.size, dt_s)
    phase = length_m*w*w*(beta2_s2_m/2 + beta3_s3_m*w/6)
    return np.fft.ifft(np.fft.fft(a)*np.exp(1j*phase))*10**(-loss_db_km*length_m/20000)

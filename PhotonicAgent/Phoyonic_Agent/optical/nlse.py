"""Periodic scalar NLSE in normalized units (hbar=1)."""
import numpy as np


def strang(field, spacing, dt, steps, mass=1., cubic=0., potential=0.):
    """i dψ/dt = [-laplacian/(2m) + V + g |ψ|²] ψ in one to three axes."""
    psi = np.array(field, complex, copy=True)
    dx = np.asarray(spacing, float)
    if not 1 <= psi.ndim <= 3 or min(psi.shape) < 2 or psi.size > 2**20 or not np.isfinite(psi).all():
        raise ValueError('Invalid field array')
    if dx.shape != (psi.ndim,) or not np.isfinite(dx).all() or np.any(dx <= 0):
        raise ValueError('One positive spacing per axis required')
    if type(steps) is not int or not 0 <= steps <= 10000 or mass <= 0 or not np.isfinite([dt,mass,cubic]).all():
        raise ValueError('Invalid evolution parameters')
    v = np.asarray(potential)
    if np.iscomplexobj(v) or not np.isfinite(v).all() or v.shape not in ((),psi.shape):
        raise ValueError('Potential must be real and scalar or grid-shaped')
    k2 = np.zeros(psi.shape)
    for i,(n,d) in enumerate(zip(psi.shape,dx)):
        shape = [1]*psi.ndim; shape[i] = n
        k2 += ((2*np.pi*np.fft.fftfreq(n,d))**2).reshape(shape)
    half_phase = np.exp(-1j*dt*k2/(4*mass))
    for _ in range(steps):
        psi = np.fft.ifftn(np.fft.fftn(psi)*half_phase)
        psi *= np.exp(-1j*dt*(v+cubic*abs(psi)**2))
        psi = np.fft.ifftn(np.fft.fftn(psi)*half_phase)
    return psi

"""Flat-spacetime transformations and free Dirac Hamiltonian, SI units."""
import numpy as np

C = 299792458.


def gamma(beta):
    if not np.isfinite(beta) or abs(beta) >= 1:
        raise ValueError('Require |v/c| < 1')
    return 1/np.sqrt((1-beta)*(1+beta))


def interval_sq(event):
    p = np.asarray(event,float)
    if p.shape != (4,) or not np.isfinite(p).all():
        raise ValueError('Expected finite (ct,x,y,z)')
    return float(p[0]**2-p[1:]@p[1:])


def boost_x(event,beta):
    interval_sq(event)
    a = np.array(event,float)
    ct,x = a[:2]
    a[:2] = gamma(beta)*np.array([ct-beta*x,x-beta*ct])
    return a


def doppler(f_hz,recession_beta):
    gamma(recession_beta)
    if not np.isfinite(f_hz) or f_hz <= 0:
        raise ValueError('Frequency must be positive')
    return f_hz*np.sqrt((1-recession_beta)/(1+recession_beta))


def vacuum_floor(length_m):
    if not np.isfinite(length_m) or length_m < 0:
        raise ValueError('Expected nonnegative path length')
    return length_m/C


def dirac(momentum,mass):
    """Four-component free particle, not a qubit or optical accelerator."""
    p = np.asarray(momentum,float)
    if p.shape != (3,) or not np.isfinite(p).all() or not np.isfinite(mass) or mass < 0:
        raise ValueError('Invalid momentum or mass')
    px,py,pz=p
    s = C*np.array([[pz,px-1j*py],[px+1j*py,-pz]])
    m = mass*C*C*np.eye(2)
    return np.block([[m,s],[s,-m]])

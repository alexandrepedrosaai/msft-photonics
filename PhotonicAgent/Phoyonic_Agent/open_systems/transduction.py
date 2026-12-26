"""Resonant converter, thermal occupation and dark-mode diagnostics."""
import numpy as np


def occupation(f_hz,t_k):
    if not np.isfinite([f_hz,t_k]).all() or f_hz <= 0 or t_k < 0:
        raise ValueError('Expected f > 0 and T >= 0')
    x = (6.62607015e-34/1.380649e-23)*f_hz/t_k if t_k else np.inf
    return float(1/np.expm1(x)) if x < 700 else 0.


def conversion(cooperativity, microwave_port, optical_port):
    c = cooperativity
    if not np.isfinite(c) or c < 0 or not (0 <= microwave_port <= 1 and 0 <= optical_port <= 1):
        raise ValueError('Invalid cooperativity or port escape fraction')
    return 4*(c/(1+c))/(1+c)*microwave_port*optical_port


def referred_noise(eta, bath_fraction, bath_n):
    if not 0 < eta <= 1 or not 0 <= bath_fraction <= 1-eta or not np.isfinite(bath_n) or bath_n < 0:
        raise ValueError('Require nonzero eta and a passive thermal bath')
    return bath_fraction*bath_n/eta


def dark_vector(left,right):
    if not np.isfinite([left,right]).all() or not max(abs(left),abs(right)):
        raise ValueError('Couplings must be finite and not both zero')
    scale = max(abs(left),abs(right))
    v = np.array([right/scale,0.,-left/scale])
    return v/np.linalg.norm(v)


def composite(eta,injection,collection,survival,error):
    """Heuristic inspired by the Zenodo record; not fidelity or capacity."""
    a = np.array([eta,injection,collection,survival,error],float)
    if np.any(~np.isfinite(a)|(a<0)|(a>1)):
        raise ValueError('Score inputs must be in [0, 1]')
    return float(a[:4].prod()*(1-a[4]))

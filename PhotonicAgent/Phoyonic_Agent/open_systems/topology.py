"""Majorana representation of a finite spinless p-wave chain."""
import numpy as np


def chain(sites,t,delta,mu):
    """Return real A such that H=(i/4) gamma.T A gamma."""
    if type(sites) is not int or not 2 <= sites <= 256 or not np.isfinite([t,delta,mu]).all():
        raise ValueError('Invalid finite chain')
    a = np.zeros((2*sites,2*sites))
    j = 2*np.arange(sites)
    a[j,j+1] = -mu
    a[j[:-1]+1,j[1:]] = t+delta
    a[j[:-1],j[1:]+1] = delta-t
    return a-a.T


def diagnostics(sites,t,delta,mu):
    e,u = np.linalg.eigh(1j*chain(sites,t,delta,mu))
    near = np.argsort(np.abs(e))[:2]
    boundary = u[np.ix_([0,1,2*sites-2,2*sites-1],near)]
    return {'min_abs_energy': float(np.min(abs(e))),
            'mean_boundary_weight': float(np.sum(abs(boundary)**2)/2),
            'particle_hole_residual': float(np.max(abs(e+e[::-1])))}


def majoranas(sites):
    if type(sites) is not int or not 1 <= sites <= 6:
        raise ValueError('Dense construction is limited to 1 to 6 sites')
    x,y,z=np.array([[0,1],[1,0]]),np.array([[0,-1j],[1j,0]]),np.diag([1,-1])
    for j in range(sites):
        for pauli in (x,y):
            op = np.ones((1,1),complex)
            for i in range(sites):
                op = np.kron(op,z if i<j else pauli if i==j else np.eye(2))
            yield op

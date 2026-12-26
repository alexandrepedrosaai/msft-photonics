"""Time-independent dense Lindblad evolution, hbar = 1."""
import numpy as np
from scipy.linalg import expm


def generator(h, jumps):
    h = np.asarray(h, complex)
    if h.ndim != 2 or h.shape[0] != h.shape[1] or not 1 <= len(h) <= 16 or not np.isfinite(h).all() or not np.allclose(h,h.conj().T,rtol=0,atol=1e-12):
        raise ValueError('A finite Hermitian Hamiltonian of order 1 to 16 is required')
    eye = np.eye(len(h))
    g = -1j*(np.kron(eye,h)-np.kron(h.T,eye))
    for item in jumps:
        a = np.asarray(item, complex)
        if a.shape != h.shape or not np.isfinite(a).all():
            raise ValueError('Invalid jump operator')
        k = a.conj().T @ a
        g += np.kron(a.conj(),a)-.5*(np.kron(eye,k)+np.kron(k.T,eye))
    return g


def evolve(rho, h, jumps, time_s):
    """h is in rad/s; jumps are in inverse square-root seconds."""
    g = generator(h,jumps)
    rho = np.asarray(rho,complex)
    n = int(np.sqrt(len(g)))
    if rho.shape != (n,n) or not np.isfinite(rho).all() or not np.isfinite(time_s) or time_s < 0:
        raise ValueError('Invalid state size or time')
    if not np.allclose(rho,rho.conj().T,rtol=0,atol=1e-12) or abs(np.trace(rho)-1)>1e-12 or np.linalg.eigvalsh(rho)[0]<-1e-12:
        raise ValueError('Density matrix must be Hermitian, PSD and trace one')
    return (expm(time_s*g) @ rho.ravel(order='F')).reshape(rho.shape,order='F')

import math
import numpy as np


def single_rail_loss(rho, eta):
    rho = np.asarray(rho, dtype=complex)
    if not 0 <= eta <= 1:
        raise ValueError("Efficiency must be in [0, 1]")
    if rho.shape != (2, 2) or not np.isfinite(rho).all():
        raise ValueError("Expected a finite 2 by 2 density matrix")
    if not np.allclose(rho, rho.conj().T, rtol=0, atol=1e-10):
        raise ValueError("Density matrix must be Hermitian")
    if abs(np.trace(rho) - 1) > 1e-10 or np.linalg.eigvalsh(rho)[0] < -1e-10:
        raise ValueError("Expected positive semidefinite density matrix of trace one")
    stay = np.diag([1, math.sqrt(eta)])
    jump = np.array([[0, math.sqrt(1 - eta)], [0, 0]])
    return stay @ rho @ stay.T + jump @ rho @ jump.T

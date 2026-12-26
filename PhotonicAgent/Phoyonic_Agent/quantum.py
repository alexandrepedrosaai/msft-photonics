"""Independent small quantum models. No quantum state is carried as classical network payload."""
import numpy as np


def kitaev_chain(sites, hopping, pairing, chemical_potential):
    """Open spinless p-wave chain: E are signed BdG energies in units of hopping in the demo."""
    upper = np.diag(np.ones(sites - 1), 1)
    h = -chemical_potential * np.eye(sites) - hopping * (upper + upper.T)
    delta = pairing * (upper - upper.T)
    energies, states = np.linalg.eigh(np.block([[h, delta], [-delta, -h]]))
    near = np.argsort(np.abs(energies), kind="stable")[:2]
    subspace = states[:, near]
    weight = (np.abs(subspace[:sites])**2 + np.abs(subspace[sites:])**2).sum(axis=1) / 2
    return {"lowest_absolute_energy": float(np.min(np.abs(energies))),
            "next_absolute_energy": float(np.sort(np.abs(energies))[2]),
            "bdg_particle_hole_residual": float(np.max(np.abs(energies+energies[::-1]))),
            "end_site_weight": float(weight[0]+weight[-1]), "site_weights": weight.tolist(),
            "ideal_bulk_topological_regime": bool(abs(chemical_potential) < 2*abs(hopping) and pairing != 0)}


def dark_transfer(duration, coupling, steps=500):
    """Three-mode CTAP. Midpoint unitary steps preserve norm; population of middle mode is tracked."""
    dt = duration / steps
    psi = np.array([1, 0, 0], dtype=complex)
    middle = 0.0
    for i in range(steps):
        theta = np.pi * (i+0.5) / (2*steps)
        left, right = coupling*np.sin(theta), coupling*np.cos(theta)
        h = np.array([[0, left, 0], [left, 0, right], [0, right, 0]])
        energy, vector = np.linalg.eigh(h)
        psi = vector @ (np.exp(-1j*dt*energy) * (vector.T @ psi))
        middle = max(middle, float(abs(psi[1])**2))
    p = np.abs(psi)**2
    return {"transfer_probability": float(p[2]), "peak_middle_population": middle,
            "state_norm_error": float(abs(p.sum()-1))}


def transduction(eta, phase_rad=0):
    """Single-rail qubit, zero-temperature pure loss. Not a microwave/optical hardware prediction."""
    amplitude = np.sqrt(eta)*np.exp(1j*phase_rad)
    survive = np.diag([1, amplitude])
    lose = np.array([[0, np.sqrt(1-eta)], [0, 0]])
    plus = np.ones(2)/np.sqrt(2)
    rho = np.outer(plus, plus)
    out = sum(k @ rho @ k.conj().T for k in (survive, lose))
    return {"conversion_efficiency": eta, "plus_state_fidelity": float((plus @ out @ plus).real),
            "trace_error": float(abs(np.trace(out)-1)),
            "minimum_density_eigenvalue": float(np.linalg.eigvalsh(out)[0])}

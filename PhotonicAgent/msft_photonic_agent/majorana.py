import numpy as np

def kitaev_spectrum(sites, hopping, pairing, chemical_potential):
    if not 2 <= sites <= 128:
        raise ValueError("Expected 2 to 128 sites")
    upper = np.eye(sites, k=1)
    normal = -chemical_potential * np.eye(sites) - hopping * (upper + upper.T)
    anomalous = pairing * (upper - upper.T)
    return np.linalg.eigvalsh(np.block([[normal, anomalous], [-anomalous, -normal]]))

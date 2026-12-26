import math

def dark_populations(left, right):
    norm = math.hypot(left, right)
    if norm == 0:
        raise ValueError("At least one dark-state coupling must be nonzero")
    return [(right / norm)**2, 0.0, (left / norm)**2]

def pure_loss_single_photon(eta):
    if not 0 <= eta <= 1:
        raise ValueError("Efficiency must lie between zero and one")
    return [1 - eta, eta]

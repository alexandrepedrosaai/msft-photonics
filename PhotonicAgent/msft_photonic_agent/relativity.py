import math
C_M_S = 299_792_458

def vacuum_latency_s(length_m):
    return length_m / C_M_S

def lorentz_factor(beta):
    if not -1 < beta < 1:
        raise ValueError("Velocity fraction must lie strictly between -1 and 1")
    return 1 / math.sqrt((1 - beta) * (1 + beta))

def longitudinal_doppler(beta):
    return lorentz_factor(beta) * (1 - beta)

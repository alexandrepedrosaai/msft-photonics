import math
from relativity import vacuum_latency_s

def propagation_s(length_m, group_index):
    if not math.isfinite(length_m) or length_m < 0 or not math.isfinite(group_index) or group_index < 1:
        raise ValueError("Expected finite nonnegative length and group index >= 1")
    return vacuum_latency_s(length_m) * group_index

def transmission(length_m, attenuation_db_km):
    return 10 ** (-attenuation_db_km * length_m / 10_000)

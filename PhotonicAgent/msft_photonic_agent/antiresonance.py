import math

def wall_resonance_m(thickness_m, glass_index, core_index, order):
    if thickness_m <= 0 or not glass_index > core_index >= 1 or type(order) is not int or order < 1:
        raise ValueError("Expected positive thickness and order, and glass index above core")
    return 2 * thickness_m * math.sqrt(glass_index**2 - core_index**2) / order

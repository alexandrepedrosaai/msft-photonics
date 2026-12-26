from optics import propagation_s, transmission
from relativity import vacuum_latency_s

def link_report(link, bits):
    if type(bits) is not int or bits < 0:
        raise ValueError("Expected nonnegative integer payload size")
    delay = propagation_s(link.length_m, link.group_index)
    serialization = ((bits + link.lanes - 1) // link.lanes) / link.lane_bps
    return {"propagation_s": delay, "vacuum_floor_s": vacuum_latency_s(link.length_m),
            "link_completion_s": delay + serialization, "power_transmission": transmission(link.length_m, link.attenuation_db_km),
            "unrepeatered_loss_db": link.attenuation_db_km * link.length_m / 1000}

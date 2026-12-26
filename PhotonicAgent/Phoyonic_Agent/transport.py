"""Scalar link budgets and a store-and-forward, multi-lane route model."""
from dataclasses import dataclass
from math import ceil, pi, sqrt

C_M_S = 299_792_458.0


def real(value, name, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError(f"{name} must be between {low} and {high}")
    return float(value)


def integer(value, name, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{name} must be an integer from {low} to {high}")
    return value


@dataclass(frozen=True)
class Route:
    name: str
    length_km: float
    span_km: float
    group_index: float
    attenuation_db_km: float
    insertion_db: float
    tx_dbm: float
    rx_min_dbm: float
    lane_gbps: float
    lanes: int
    regeneration_us: float
    compute_after_span: int

    def __post_init__(self):
        if not isinstance(self.name, str) or not 1 <= len(self.name) <= 80:
            raise ValueError("Route name must be 1 to 80 characters")
        for key, lo, hi in (
            ("length_km", 0.001, 50_000), ("span_km", 0.001, 1000),
            ("group_index", 1, 3), ("attenuation_db_km", 0, 100),
            ("insertion_db", 0, 100), ("tx_dbm", -100, 50),
            ("rx_min_dbm", -150, 50), ("lane_gbps", 0.001, 2000),
            ("regeneration_us", 0, 1_000_000),
        ):
            real(getattr(self, key), key, lo, hi)
        integer(self.lanes, "lanes", 1, 128)
        if not 2 <= self.span_count <= 1000:
            raise ValueError("Route must contain 2 to 1000 spans")
        integer(self.compute_after_span, "compute_after_span", 1, self.span_count - 1)

    @property
    def span_count(self):
        return ceil(self.length_km / self.span_km)

    @property
    def propagation_ms(self):
        return self.length_km * 1e6 * self.group_index / C_M_S

    @property
    def margin_db(self):
        return self.tx_dbm - self.span_km * self.attenuation_db_km - self.insertion_db - self.rx_min_dbm

    def simulate(self, frames, compute_us, engines):
        """Greedy, deterministic list scheduler. Times are service-model outputs, not wall-clock timings."""
        real(compute_us, "compute_us", 0, 1e6)
        integer(engines, "engines", 1, 128)
        if self.margin_db < 0:
            raise ValueError(f"{self.name}: negative worst-span optical margin")
        links = [[0.0] * self.lanes for _ in range(self.span_count)]
        workers = [0.0] * engines
        completion = []
        for before, after in frames:
            t = 0.0
            bits = integer(before, "input frame bits", 1, 2**40)
            integer(after, "output frame bits", 1, 2**40)
            for i, lanes in enumerate(links):
                km = min(self.span_km, self.length_km - i * self.span_km)
                lane = min(range(self.lanes), key=lanes.__getitem__)
                end_tx = max(t, lanes[lane]) + bits / (self.lane_gbps * 1e6)
                lanes[lane] = end_tx
                t = end_tx + km * 1e6 * self.group_index / C_M_S
                if i + 1 < self.span_count:
                    t += self.regeneration_us / 1000
                if i + 1 == self.compute_after_span:
                    engine = min(range(engines), key=workers.__getitem__)
                    t = max(t, workers[engine]) + compute_us / 1000
                    workers[engine] = t
                    bits = after
            completion.append(t)
        return {
            "span_count": self.span_count,
            "propagation_ms": self.propagation_ms,
            "worst_span_margin_db": self.margin_db,
            "modeled_makespan_ms": max(completion),
            "frame_finish_ms": completion,
        }


def capillary_screen(wavelength_nm, radius_um, glass_index, wall_um, nested_wall_um):
    """Idealized hollow capillary group index plus wall resonance screening, not a DNANF mode solver."""
    wavelength = real(wavelength_nm, "wavelength_nm", 300, 5000) / 1000
    radius = real(radius_um, "radius_um", 2, 1000)
    glass = real(glass_index, "glass_index", 1.01, 3)
    ratio = 2.4048255577 * wavelength / (2 * pi * radius)
    k = 2.4048255577 / (2 * pi * radius)
    ng = 1 / sqrt(1 - ratio**2)
    derivative_per_um = k*k*wavelength * ng**3
    walls = [real(v, "wall thickness (um)", 0.01, 10) for v in (wall_um, nested_wall_um)]
    return {"ideal_group_index": ng,
            "ideal_dispersion_ps_nm_km": derivative_per_um * 1e12 / C_M_S,
            "wall_resonance_nm": [[2000*t*sqrt(glass*glass-1)/m for m in (1, 2, 3)] for t in walls]}


def microled_array(lanes, lane_gbps, tx_dbm, coupling_db, receiver_dbm):
    """Independent local optical lanes; no coherent phase or long-haul MicroLED assumption."""
    return {"aggregate_raw_gbps": integer(lanes, "microLED lanes", 1, 1024) * real(lane_gbps, "microLED lane rate", 0.001, 100),
            "per_lane_margin_db": real(tx_dbm, "microLED launch", -100, 50)
            - real(coupling_db, "microLED coupling loss", 0, 100)
            - real(receiver_dbm, "microLED sensitivity", -150, 50)}

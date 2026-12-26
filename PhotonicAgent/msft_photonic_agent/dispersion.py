import math
import numpy as np


def gaussian_width_s(width_s, beta2_s2_m, length_m):
    if not all(map(math.isfinite, (width_s, beta2_s2_m, length_m))) or width_s <= 0 or length_m < 0:
        raise ValueError("Expected finite values, positive width and nonnegative length")
    return math.hypot(width_s, beta2_s2_m * length_m / width_s)


def propagate(field, dt_s, length_m, beta2_s2_m, loss_db_km=0):
    field = np.asarray(field, dtype=complex)
    if field.ndim != 1 or field.size < 2 or not np.isfinite(field).all():
        raise ValueError("Expected a finite vector of field samples")
    if not all(map(math.isfinite, (dt_s, length_m, beta2_s2_m, loss_db_km))) or dt_s <= 0 or min(length_m, loss_db_km) < 0:
        raise ValueError("Invalid sampling, length, dispersion or attenuation")
    omega = 2 * np.pi * np.fft.fftfreq(field.size, dt_s)
    gain = 10 ** (-loss_db_km * length_m / 20_000)
    spectrum = np.fft.fft(field) * np.exp(0.5j * beta2_s2_m * length_m * omega**2)
    return gain * np.fft.ifft(spectrum)

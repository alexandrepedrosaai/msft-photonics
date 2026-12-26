import numpy as np

def quantize(x):
    peak = float(np.max(np.abs(x)))
    scale = peak / 127 if peak else 1.0
    return np.rint(x / scale).clip(-127, 127).astype(np.int8), scale

def inference(x, weights):
    a, sa = quantize(x)
    b, sb = quantize(weights)
    return (a.astype(np.int64) @ b.astype(np.int64)) * (sa * sb)

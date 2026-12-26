"""Quantized payloads and a passive SVD transfer model with digital readout."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Quantized:
    values: np.ndarray
    scale: float

    @classmethod
    def encode(cls, x):
        x = np.asarray(x, dtype=np.float64)
        if x.ndim != 2 or not x.size or not np.isfinite(x).all():
            raise ValueError("A nonempty, finite two-dimensional tensor is required")
        peak = float(np.max(np.abs(x)))
        scale = max(peak / 127, np.finfo(np.float64).tiny) if peak else 1.0
        return cls(np.clip(np.rint(x / scale), -127, 127).astype(np.int8), scale)

    @property
    def bits(self):
        # Int8 values and one float64 scale. Shape and model ID are out of band.
        return (self.values.nbytes + 8) * 8

    def decode(self):
        return self.values.astype(np.float64) * self.scale


class PassiveLayer:
    def __init__(self, weights, insertion_db):
        self.u, self.singular, self.vh = np.linalg.svd(weights, full_matrices=False)
        self.gain = max(float(self.singular[0]), 1e-30)
        self.transmission = 10 ** (-insertion_db / 20)
        self.mask = self.singular / self.gain

    def apply(self, x, noise_std, rng):
        field = ((x @ self.u) * self.mask) @ self.vh
        measured = self.transmission * field + rng.normal(0, noise_std, field.shape)
        return measured * (self.gain / self.transmission)


def execute(inputs, weights, bias, *, shard_rows, workers, insertion_db, noise_std, seed):
    layer = PassiveLayer(Quantized.encode(weights).decode(), insertion_db)
    shards = [inputs[i:i+shard_rows] for i in range(0, len(inputs), shard_rows)]
    seeds = np.random.SeedSequence(seed).spawn(len(shards))

    def process(work):
        values, prng_seed = work
        inbound = Quantized.encode(values)
        analog = layer.apply(inbound.decode(), noise_std, np.random.default_rng(prng_seed))
        outbound = Quantized.encode(np.maximum(analog + bias, 0))
        return inbound.bits, outbound.bits, outbound.decode()

    with ThreadPoolExecutor(max_workers=workers) as pool:
        staged = list(pool.map(process, zip(shards, seeds, strict=True)))
    predicted = np.concatenate([item[2] for item in staged])
    reference = np.maximum(inputs @ weights + bias, 0)
    error = predicted - reference
    return [(a, b) for a, b, _ in staged], predicted, {
        "shards": len(shards), "input_payload_bits": sum(a for a, _, _ in staged),
        "output_payload_bits": sum(b for _, b, _ in staged),
        "relative_l2_error": float(np.linalg.norm(error) / max(np.linalg.norm(reference), 1e-30)),
        "max_absolute_error": float(np.max(np.abs(error))),
        "max_passive_singular_value": float(layer.mask.max()),
    }

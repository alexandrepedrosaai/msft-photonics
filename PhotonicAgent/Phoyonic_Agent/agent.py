"""Orchestrate a reproducible hybrid photonics experiment."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from . import __version__
from .compute import execute
from .quantum import dark_transfer, kitaev_chain, transduction
from .transport import C_M_S, Route, capillary_screen, integer, microled_array, real


def load(path):
    with Path(path).open('rb') as stream:
        raw = stream.read(1000001)
    if len(raw) > 1000000:
        raise ValueError('Scenario exceeds 1 MB')
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError('Duplicate scenario key')
        return obj
    cfg = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(cfg, dict) or type(cfg.get('schema')) is not int or cfg['schema'] != 1:
        raise ValueError('Expected schema 1')
    return cfg, sha256(raw).hexdigest()


def run(cfg, digest, workers=4):
    integer(workers, 'local workers', 1, 32)
    if not isinstance(cfg['routes'], list) or not 1 <= len(cfg['routes']) <= 8:
        raise ValueError('Provide 1 to 8 route profiles')
    routes = [Route(**r) for r in cfg['routes']]
    if len({r.name for r in routes}) != len(routes):
        raise ValueError('Route names must be unique')
    w, c, q = (cfg[k] for k in ('workload','compute','quantum'))
    rows = integer(w['rows'], 'rows', 1, 8192)
    width = integer(w['input_width'], 'input width', 1, 256)
    outputs = integer(w['output_width'], 'output width', 1, 256)
    shard = integer(w['shard_rows'], 'shard rows', 1, rows)
    if (rows+shard-1)//shard * sum(r.span_count*r.lanes for r in routes) > 8000000:
        raise ValueError('Frame/span/lane sweep too large')
    seed = integer(w['seed'], 'seed', 0, 2**32-1)
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(rows,width))
    weights = rng.normal(0, 1/np.sqrt(width), size=(width,outputs))
    bias = rng.normal(0, 0.1, size=outputs)
    mesh = real(c['mesh_db'], 'mesh insertion', 0, 60)
    package = real(c['package_db'], 'package insertion', 0, 60)
    bits, prediction, error = execute(x, weights, bias, shard_rows=shard, workers=workers,
        insertion_db=mesh+package, noise_std=real(c['noise_std'], 'noise std', 0, 1), seed=seed)
    transport = []
    for r in routes:
        record = r.simulate(bits, c['service_us'], c['engines'])
        serial = replace(r, lanes=1).simulate(bits, c['service_us'], 1)
        transport.append(dict(record, name=r.name, length_km=r.length_km, lanes=r.lanes,
            group_velocity_fraction_c=1/r.group_index, vacuum_floor_ms=r.length_km*1e6/C_M_S,
            compute_after_span=r.compute_after_span, single_lane_single_engine_ms=serial['modeled_makespan_ms']))
    duration = real(q['duration'], 'interaction duration', 0, 200)
    coupling = real(q['coupling'], 'coupling', 0, 20)
    with ThreadPoolExecutor(max_workers=min(workers,3)) as pool:
        chain = pool.submit(kitaev_chain, integer(q['sites'], 'sites', 3, 96),
            real(q['hopping'], 'hopping', 0.00001, 100), real(q['pairing'], 'pairing', -100, 100),
            real(q['mu'], 'chemical potential', -100, 100))
        mode = pool.submit(dark_transfer, duration, coupling, max(500, int(duration*coupling*10)))
        transfer = pool.submit(transduction, real(q['eta'], 'eta', 0, 1), real(q['phase'], 'phase rad', -np.pi, np.pi))
        quantum = {'kitaev_chain':chain.result(), 'dark_bright_transfer':mode.result(), 'pure_loss_transduction':transfer.result()}
    return {'project':'MSFT Photonic Agent', 'version':__version__, 'scenario_sha256':digest,
        'data_origin':'Synthetic research scenario, not measurements or an Azure service',
        'transport':transport, 'inference':error, 'quantum':quantum,
        'capillary_screen':capillary_screen(**cfg['geometry']), 'local_microled_array':microled_array(**cfg['microled']),
        'architecture':dict(c, optical_action='Passive SVD field transform at a regenerator site'),
        'output_preview':prediction[:2].tolist()}

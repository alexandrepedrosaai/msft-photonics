"""Run the v0.1 agent plus component-level physics diagnostics."""
import argparse
import json
from pathlib import Path
import numpy as np
from ..agent import load, run
from ..open_systems.lindblad import evolve
from ..open_systems.topology import diagnostics
from ..open_systems.transduction import occupation, conversion, composite, referred_noise
from ..optical.circuits import gaussian_overlap, ring_through
from ..optical.fiber import wall_resonances
from ..optical.nlse import strang
from ..relativity.kinematics import vacuum_floor, boost_x, interval_sq


def study(base, extension, workers):
    cfg, digest = load(base)
    x = json.loads(Path(extension).read_text(encoding='utf-8'))
    result = run(cfg,digest,workers)
    a = x['converter']
    eta = conversion(a['cooperativity'],a['microwave_escape'],a['optical_escape'])
    nth = occupation(a['frequency_hz'],a['temperature_k'])
    p = x['packaging']
    coupling = gaussian_overlap(p['waist_a_m'],p['waist_b_m'],p['offset_m'])
    length = cfg['routes'][0]['length_km']*1000
    event = np.array([length,length,0,0])
    boosted = boost_x(event,x['observer_beta'])
    rho = evolve(np.diag([0,1]),np.zeros((2,2)),[np.array([[0,np.sqrt(x['decay_hz'])],[0,0]])],x['time_s'])
    q = cfg['quantum']
    grid = np.arange(16)/16
    wave = np.exp(2j*np.pi*grid[:,None,None])*np.ones((1,16,16))
    later = strang(wave,[1/16]*3,.01,8,cubic=.2)
    result['physics_extension'] = {
        'vacuum_floor_s': vacuum_floor(length),
        'boosted_null_interval_relative_residual': abs(interval_sq(boosted))/length**2,
        'thermal_occupation': nth,
        'converter_efficiency': eta,
        'input_referred_added_quanta': referred_noise(eta,a['bath_output_fraction'],nth),
        'gaussian_packaging_efficiency': float(coupling),
        'wall_resonance_wavelengths_m': wall_resonances(**x['wall']).tolist(),
        'ring_power_at_resonance': float(abs(ring_through(0.,**x['ring']))**2),
        'gksl_excited_population': float(rho[1,1].real),
        'majorana_hamiltonian': diagnostics(q['sites'],q['hopping'],q['pairing'],q['mu']),
        'nlse_norm_ratio': float(np.vdot(later,later).real/np.vdot(wave,wave).real),
        'single_span_heuristic_not_fidelity': composite(eta,coupling,coupling,x['single_span_survival'],x['assumed_topological_error'])}
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',default='scenarios/hyperscale-15000km.json')
    p.add_argument('--extension',default='scenarios/physics-extension.json')
    p.add_argument('--workers',type=int,default=2)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    args.output.write_text(json.dumps(study(args.base,args.extension,args.workers),indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()

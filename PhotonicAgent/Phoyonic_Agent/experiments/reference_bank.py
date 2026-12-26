"""Generate simulated multicarrier span waveforms, not measured fiber data."""
import argparse
import csv
from pathlib import Path
from itertools import product
import numpy as np
from ..optical.fiber import propagate_envelope

N = 32768
DT_S = 2.5e-12
SEED = 130724
PROFILES = {'low_dispersion_proxy':(-0.4e-27,0.03e-39,0.06),
            'near_zero_dispersion_proxy':(0.03e-27,0.09e-39,0.10),
            'conventional_proxy':(-21e-27,0.12e-39,0.19)}


def input_frame(frame_id):
    """Deterministic complex-baseband quadrature phases on 2048 subcarriers."""
    rng = np.random.Generator(np.random.PCG64(SEED+frame_id))
    phase = np.array([1,1j,-1,-1j])[rng.integers(0,4,2048)]
    spectrum = np.zeros(N,complex)
    spectrum[1:1025] = phase[:1024]
    spectrum[-1024:] = phase[1024:]
    return np.fft.ifft(spectrum)*N/np.sqrt(2048)


def generate(output):
    output.mkdir(parents=True,exist_ok=True)
    for name,(b2,b3,loss) in PROFILES.items():
        cases = list(product((10.,20.,40.,80.), range(8)))
        fields = np.empty((len(cases),N),np.complex64)
        rows = []
        for i,(km,frame) in enumerate(cases):
            x = input_frame(frame)
            y = propagate_envelope(x,DT_S,1000*km,b2,b3,loss)
            fields[i] = y
            measured = float(np.mean(abs(y)**2)/np.mean(abs(x)**2))
            target = 10**(-loss*km/10)
            if abs(measured-target)>2e-12:
                raise RuntimeError('Parseval power check failed')
            rows.append((i,frame,km,DT_S,b2,b3,loss,measured,target))
        np.save(output/f'{name}.npy',fields,allow_pickle=False)
        with (output/f'{name}.csv').open('w',newline='',encoding='utf-8') as f:
            w=csv.writer(f)
            w.writerow(['array_row','frame_id','length_km','dt_s','beta2_s2_m','beta3_s3_m','loss_db_km','power_ratio','analytical_power_ratio'])
            w.writerows(rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    generate(p.parse_args().output)


if __name__=='__main__':
    main()

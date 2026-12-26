"""Verify C++ field propagation against the Python FFT model."""
import subprocess
import sys
import numpy as np
from photonic_agent.optical.fiber import propagate_envelope


def check(binary):
    n,dt=128,2e-12
    for k in (-11,0,7):
        a=np.exp(2j*np.pi*k*np.arange(n)/n)
        omega=2*np.pi*k/(n*dt)
        args=(omega,33e3,-2.1e-26,.7e-40,.21)
        real,imag=map(float,subprocess.check_output([binary,*map(str,args)],text=True).split())
        np.testing.assert_allclose(propagate_envelope(a,dt,*args[1:]),complex(real,imag)*a,atol=2e-13)
    print('C++/Python complex transfer agrees for three FFT bins.')


if __name__=='__main__':
    check(sys.argv[1])

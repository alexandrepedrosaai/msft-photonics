import cupy as cp
import numpy as np
import scipy.fft as fft_cpu

class NLSE3D_Lindblad_GPU:
    def __init__(self, nx, ny, nz, dx, dy, dz, dt, g=1.0, potential=None):
        self.nx, self.ny, self.nz = nx, ny, nz
        self.dx, self.dy, self.dz = dx, dy, dz
        self.dt = dt
        self.g = g

        self.psi = cp.zeros((nx, ny, nz), dtype=cp.complex128)

        if potential is None:
            self.V = cp.zeros_like(self.psi)
        else:
            self.V = cp.asarray(potential)

        # k-space Laplacian
        kx = cp.fft.fftfreq(nx, d=dx) * 2 * cp.pi
        ky = cp.fft.fftfreq(ny, d=dy) * 2 * cp.pi
        kz = cp.fft.fftfreq(nz, d=dz) * 2 * cp.pi
        KX, KY, KZ = cp.meshgrid(kx, ky, kz, indexing="ij")
        self.k2 = KX**2 + KY**2 + KZ**2

        self.exp_linear = cp.exp(-0.5j * self.k2 * dt)

        self.lindblad_ops = []

    def add_lindblad(self, operator, rate):
        self.lindblad_ops.append((operator, rate))

    def initialize_gaussian(self, width=5.0):
        x = (cp.arange(self.nx) - self.nx/2) * self.dx
        y = (cp.arange(self.ny) - self.ny/2) * self.dy
        z = (cp.arange(self.nz) - self.nz/2) * self.dz
        X, Y, Z = cp.meshgrid(x, y, z, indexing="ij")
        self.psi = cp.exp(-(X**2 + Y**2 + Z**2)/(2*width**2))
        self.psi /= cp.sqrt(cp.sum(cp.abs(self.psi)**2))

    def step_hamiltonian(self):
        psi_k = cp.fft.fftn(self.psi)
        psi_k *= self.exp_linear
        psi = cp.fft.ifftn(psi_k)
        psi *= cp.exp(-1j * (self.V + self.g * cp.abs(psi)**2) * self.dt)
        self.psi = psi

    def step_lindblad(self):
        psi = self.psi
        for op, rate in self.lindblad_ops:
            Lpsi = op(psi)
            psi -= 0.5 * rate * op(Lpsi)
            psi += cp.sqrt(rate) * Lpsi
        self.psi = psi

    def step(self):
        self.step_hamiltonian()
        self.step_lindblad()
        self.psi /= cp.sqrt(cp.sum(cp.abs(self.psi)**2))

    def run(self, steps):
        for _ in range(steps):
            self.step()

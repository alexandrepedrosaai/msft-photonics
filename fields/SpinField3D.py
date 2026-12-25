import numpy as np

class SpinField3D:
    """
    Campo de spin 1/2 em 3D:
      - spinor de 2 componentes
      - operadores de Pauli
      - gradiente, laplaciano, corrente
      - acoplamento gauge U(1)
      - dissipação Lindblad
      - projeções TE/TM
      - integração com NLSE e Majorana

    Compatível com:
      Grid3D, FFT3D, PauliOperators, GaugeU1Operators,
      LindbladOperators, VectorOperators3D.
    """

    def __init__(self, grid, fft, pauli_ops,
                 gauge_ops=None, lindblad_ops=None, vector_ops=None):

        self.grid = grid
        self.fft = fft
        self.pauli = pauli_ops
        self.gauge = gauge_ops
        self.lindblad = lindblad_ops
        self.vector = vector_ops

        # spinor de 2 componentes
        self.psi = np.zeros((2, grid.Nx, grid.Ny, grid.Nz), dtype=complex)

    # ------------------------------------------------------------
    # Inicialização
    # ------------------------------------------------------------

    def initialize_gaussian(self, sigma=5e-6):
        g = self.grid.gaussian(sigma)
        self.psi[0] = g
        self.psi[1] = g

    def initialize_plane_wave(self, kx=0, ky=0, kz=0):
        pw = self.grid.plane_wave(kx, ky, kz)
        self.psi[0] = pw
        self.psi[1] = pw

    # ------------------------------------------------------------
    # Operadores de spin
    # ------------------------------------------------------------

    def apply_pauli(self, sigma):
        return self.pauli.apply(sigma, self.psi)

    def sigma_x(self):
        return self.apply_pauli(self.pauli.sx)

    def sigma_y(self):
        return self.apply_pauli(self.pauli.sy)

    def sigma_z(self):
        return self.apply_pauli(self.pauli.sz)

    # ------------------------------------------------------------
    # Operadores diferenciais
    # ------------------------------------------------------------

    def gradient(self):
        dx0, dy0, dz0 = self.fft.gradient(self.psi[0])
        dx1, dy1, dz1 = self.fft.gradient(self.psi[1])
        return (dx0, dy0, dz0), (dx1, dy1, dz1)

    def laplacian(self):
        return np.array([
            self.fft.laplacian(self.psi[0]),
            self.fft.laplacian(self.psi[1])
        ])

    # ------------------------------------------------------------
    # Acoplamento gauge U(1)
    # ------------------------------------------------------------

    def gauge_coupling(self, Ax, Ay, Az, A0=0):
        if self.gauge is None:
            return self.psi

        out = np.zeros_like(self.psi)
        for i in range(2):
            dx, dy, dz = self.gauge.covariant_gradient(self.psi[i], Ax, Ay, Az)
            out[i] = dx + dy + dz - 1j*A0*self.psi[i]
        return out

    # ------------------------------------------------------------
    # Dinâmica linear tipo NLSE
    # ------------------------------------------------------------

    def evolve_linear(self, dt, beta):
        """
        Evolução linear tipo NLSE:
            psi -> exp(-i dt β ∇²/2) psi
        """
        for i in range(2):
            self.psi[i] = self.fft.split_step_linear(self.psi[i], dt, beta)

    # ------------------------------------------------------------
    # Dissipação Lindblad
    # ------------------------------------------------------------

    def apply_lindblad(self, L):
        if self.lindblad is None:
            return

        out = np.zeros_like(self.psi)
        for i in range(2):
            out[i] = self.lindblad.dissipator(L, self.psi[i])
        self.psi += out

    # ------------------------------------------------------------
    # Projeções TE/TM
    # ------------------------------------------------------------

    def project_TE(self):
        if self.vector is None:
            return self.psi

        out = np.zeros_like(self.psi)
        for i in range(2):
            Fx, Fy, Fz = self.vector.project_TE(self.psi[i],
                                                self.psi[i],
                                                self.psi[i])
            out[i] = Fx
        return out

    def project_TM(self):
        if self.vector is None:
            return self.psi

        out = np.zeros_like(self.psi)
        for i in range(2):
            Fx, Fy, Fz = self.vector.project_TM(self.psi[i],
                                                self.psi[i],
                                                self.psi[i])
            out[i] = Fx
        return out

    # ------------------------------------------------------------
    # Densidade, corrente e energia
    # ------------------------------------------------------------

    def density(self):
        rho = np.abs(self.psi[0])**2 + np.abs(self.psi[1])**2
        return rho

    def spin_density(self):
        """
        s = psi† σ psi
        """
        sx = (self.psi[0].conjugate()*self.psi[1] +
              self.psi[1].conjugate()*self.psi[0]).real

        sy = (-1j*self.psi[0].conjugate()*self.psi[1] +
               1j*self.psi[1].conjugate()*self.psi[0]).real

        sz = (np.abs(self.psi[0])**2 - np.abs(self.psi[1])**2).real

        return sx, sy, sz

    def current(self):
        """
        j = Im(psi* ∇ psi)
        """
        (dx0, dy0, dz0), (dx1, dy1, dz1) = self.gradient()

        jx = (self.psi[0].conjugate()*dx0 +
              self.psi[1].conjugate()*dx1).imag

        jy = (self.psi[0].conjugate()*dy0 +
              self.psi[1].conjugate()*dy1).imag

        jz = (self.psi[0].conjugate()*dz0 +
              self.psi[1].conjugate()*dz1).imag

        return jx, jy, jz

    def energy(self, beta):
        lap = self.laplacian()
        E = 0
        for i in range(2):
            E += np.sum((self.psi[i].conjugate() * (-beta*lap[i])).real)
        return E * self.grid.volume_element()

    # ------------------------------------------------------------
    # Normalização e utilidades
    # ------------------------------------------------------------

    def normalize(self):
        rho = self.density()
        N = np.sqrt(np.sum(rho) * self.grid.volume_element())
        self.psi /= N

    def info(self):
        return {
            "type": "SpinField3D",
            "shape": self.grid.shape(),
            "norm": float(np.sum(self.density()) * self.grid.volume_element())
        }

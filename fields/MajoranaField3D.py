import numpy as np
class MajoranaField3D:
    """
    Campo Majorana 3D:
      - spinor real de 4 componentes
      - projeção Majorana: psi = C psi*
      - evolução espectral via FFT
      - acoplamento Dirac–Majorana
      - acoplamento gauge U(1)
      - dissipação Lindblad Majorana
      - modos TE/TM aplicados ao spinor

    Compatível com:
      Grid3D, FFT3D, DiracOperators, GaugeU1Operators,
      LindbladOperators, VectorOperators3D.
    """

    def __init__(self, grid, fft, dirac_ops, gauge_ops=None, lindblad_ops=None, vector_ops=None):
        self.grid = grid
        self.fft = fft
        self.dirac = dirac_ops
        self.gauge = gauge_ops
        self.lindblad = lindblad_ops
        self.vector = vector_ops

        # spinor Majorana real (4 componentes)
        self.psi = np.zeros((4, grid.Nx, grid.Ny, grid.Nz), dtype=complex)

        # matriz de conjugação de carga C (representação padrão)
        self.C = np.block([
            [np.zeros((2,2)), 1j*np.eye(2)],
            [1j*np.eye(2), np.zeros((2,2))]
        ])
     def initialize_gaussian(self, sigma=5e-6):
        """
        Inicializa spinor Majorana com pacote gaussiano real.
        """
        g = self.grid.gaussian(sigma)
        for i in range(4):
            self.psi[i] = g.real

    def initialize_plane_wave(self, kx=0, ky=0, kz=0):
        """
        Inicializa spinor Majorana com onda plana real.
        """
        pw = self.grid.plane_wave(kx, ky, kz)
        for i in range(4):
            self.psi[i] = pw.real
    def project_majorana(self):
        """
        Impõe condição Majorana:
            psi = C psi*
        """
        psi_new = np.zeros_like(self.psi)
        for i in range(4):
            psi_new[i] = sum(self.C[i,j] * self.psi[j].conjugate() for j in range(4))
        self.psi = psi_new.real
     def apply_dirac_matrix(self, M):
        """
        Aplica matriz Dirac 4x4 ao spinor Majorana.
        """
        out = np.zeros_like(self.psi)
        for i in range(4):
            out[i] = sum(M[i,j] * self.psi[j] for j in range(4))
        return out

    def kinetic_term(self):
        """
        Termo cinético Dirac: α·p psi
        """
        px = self.fft.KX
        py = self.fft.KY
        pz = self.fft.KZ

        psi_k = np.array([self.fft.fft(self.psi[i]) for i in range(4)])

        out_k = (
            self.dirac.alpha_x @ psi_k +
            self.dirac.alpha_y @ psi_k +
            self.dirac.alpha_z @ psi_k
        )

        return np.array([self.fft.ifft(out_k[i]) for i in range(4)])
    def gauge_coupling(self, Ax, Ay, Az, A0=0):
        """
        Termo de acoplamento gauge:
            (∇ - iA) psi
        """
        if self.gauge is None:
            return self.psi

        out = np.zeros_like(self.psi)
        for i in range(4):
            dx, dy, dz = self.gauge.covariant_gradient(self.psi[i], Ax, Ay, Az)
            out[i] = dx + dy + dz - 1j*A0*self.psi[i]
        return out
    def evolve_linear(self, dt, mass):
        """
        Evolução linear:
            psi -> psi - i dt (α·p + β m) psi
        """
        kinetic = self.kinetic_term()
        mass_term = self.apply_dirac_matrix(self.dirac.beta) * mass

        self.psi = self.psi - 1j * dt * (kinetic + mass_term)
        self.project_majorana()
    def absorb_complex_field(self, phi):
        """
        Converte campo complexo phi em spinor Majorana real:
            psi_i = Re(phi), Im(phi), Re(phi), Im(phi)
        """
        self.psi[0] = phi.real
        self.psi[1] = phi.imag
        self.psi[2] = phi.real
        self.psi[3] = phi.imag
        self.project_majorana()
    def apply_lindblad(self, L):
        """
        Aplica dissipador Lindblad ao spinor Majorana:
            D[psi] = L psi - 1/2 L†L psi
        """
        if self.lindblad is None:
            return

        out = np.zeros_like(self.psi)
        for i in range(4):
            out[i] = self.lindblad.dissipator(L, self.psi[i])
        self.psi += out.real
        self.project_majorana()
    def apply_lindblad(self, L):
        """
        Aplica dissipador Lindblad ao spinor Majorana:
            D[psi] = L psi - 1/2 L†L psi
        """
        if self.lindblad is None:
            return

        out = np.zeros_like(self.psi)
        for i in range(4):
            out[i] = self.lindblad.dissipator(L, self.psi[i])
        self.psi += out.real
        self.project_majorana()
    def project_TE(self):
        """
        Aplica projeção TE componente a componente.
        """
        if self.vector is None:
            return self.psi

        out = np.zeros_like(self.psi)
        for i in range(4):
            Fx, Fy, Fz = self.vector.project_TE(self.psi[i], self.psi[i], self.psi[i])
            out[i] = Fx.real
        return out

    def project_TM(self):
        """
        Aplica projeção TM componente a componente.
        """
        if self.vector is None:
            return self.psi

        out = np.zeros_like(self.psi)
        for i in range(4):
            Fx, Fy, Fz = self.vector.project_TM(self.psi[i], self.psi[i], self.psi[i])
            out[i] = Fx.real
        return out
    def density(self):
        """
        ρ = psi† psi
        """
        rho = np.zeros(self.grid.shape(), dtype=float)
        for i in range(4):
            rho += np.abs(self.psi[i])**2
        return rho

    def current(self):
        """
        j = psi† α psi
        """
        jx = np.zeros(self.grid.shape(), dtype=float)
        jy = np.zeros(self.grid.shape(), dtype=float)
        jz = np.zeros(self.grid.shape(), dtype=float)

        for i in range(4):
            for j in range(4):
                jx += (self.dirac.alpha_x[i,j] * self.psi[i].conjugate() * self.psi[j]).real
                jy += (self.dirac.alpha_y[i,j] * self.psi[i].conjugate() * self.psi[j]).real
                jz += (self.dirac.alpha_z[i,j] * self.psi[i].conjugate() * self.psi[j]).real

        return jx, jy, jz

    def energy(self, mass):
        """
        Energia Majorana:
            E = ∫ psi† (α·p + β m) psi dV
        """
        kinetic = self.kinetic_term()
        mass_term = self.apply_dirac_matrix(self.dirac.beta) * mass

        E = 0
        for i in range(4):
            E += np.sum((self.psi[i].conjugate() * (kinetic[i] + mass_term[i])).real)

        return E * self.grid.volume_element()
     def normalize(self):
        """
        Normaliza spinor Majorana:
            psi -> psi / sqrt(∫ psi† psi dV)
        """
        rho = self.density()
        N = np.sqrt(np.sum(rho) * self.grid.volume_element())
        self.psi /= N

    def info(self):
        return {
            "type": "MajoranaField3D",
            "shape": self.grid.shape(),
            "norm": float(np.sum(self.density()) * self.grid.volume_element())
        }

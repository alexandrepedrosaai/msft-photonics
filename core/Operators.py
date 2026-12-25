import numpy as np

# ================================================================
# Operadores escalares e vetoriais gerais
# ================================================================

class ScalarOperators3D:
    """
    Operadores escalares:
      - grad
      - laplaciano
      - divergência
      - filtros espectrais
    Dependem de um objeto FFT3D.
    """

    def __init__(self, fft):
        self.fft = fft

    def gradient(self, psi):
        return self.fft.gradient(psi)

    def laplacian(self, psi):
        return self.fft.laplacian(psi)

    def divergence(self, Fx, Fy, Fz):
        return self.fft.divergence(Fx, Fy, Fz)

    def curl(self, Fx, Fy, Fz):
        return self.fft.curl(Fx, Fy, Fz)

    def filter_uv(self, psi, kmax):
        return self.fft.filter_uv(psi, kmax)

    def filter_ir(self, psi, kmin):
        return self.fft.filter_ir(psi, kmin)

    def filter_band(self, psi, kmin, kmax):
        return self.fft.filter_band(psi, kmin, kmax)


# ================================================================
# Operadores vetoriais TE/TM
# ================================================================

class VectorOperators3D:
    """
    Operadores vetoriais:
      - projeções TE/TM
      - decomposição longitudinal/transversal
    """

    def __init__(self, fft):
        self.fft = fft

    def project_TE(self, Fx, Fy, Fz):
        return self.fft.mode_TE(Fx, Fy, Fz)

    def project_TM(self, Fx, Fy, Fz):
        return self.fft.mode_TM(Fx, Fy, Fz)

    def longitudinal(self, Fx, Fy, Fz):
        divF = self.fft.divergence(Fx, Fy, Fz)
        Fx_l = self.fft.ifft(self.fft.fft(divF) * self.fft.KX / self.fft.K2)
        Fy_l = self.fft.ifft(self.fft.fft(divF) * self.fft.KY / self.fft.K2)
        Fz_l = self.fft.ifft(self.fft.fft(divF) * self.fft.KZ / self.fft.K2)
        return Fx_l, Fy_l, Fz_l

    def transverse(self, Fx, Fy, Fz):
        Fx_l, Fy_l, Fz_l = self.longitudinal(Fx, Fy, Fz)
        return Fx - Fx_l, Fy - Fy_l, Fz - Fz_l


# ================================================================
# Operadores de spin (Pauli)
# ================================================================

class PauliOperators:
    """
    Matrizes de Pauli:
      σx, σy, σz
    """

    def __init__(self):
        self.sx = np.array([[0, 1], [1, 0]], dtype=complex)
        self.sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
        self.sz = np.array([[1, 0], [0, -1]], dtype=complex)

    def apply(self, sigma, spinor):
        """
        Aplica σ_i em spinor de 2 componentes.
        spinor shape: (2, Nx, Ny, Nz)
        """
        out = np.zeros_like(spinor, dtype=complex)
        out[0] = sigma[0,0]*spinor[0] + sigma[0,1]*spinor[1]
        out[1] = sigma[1,0]*spinor[0] + sigma[1,1]*spinor[1]
        return out


# ================================================================
# Operadores Dirac (matrizes α, β, γ)
# ================================================================

class DiracOperators:
    """
    Matrizes Dirac (representação padrão):
      α_i, β, γ^μ
    """

    def __init__(self):
        # matrizes Pauli
        sx = np.array([[0, 1], [1, 0]], dtype=complex)
        sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
        sz = np.array([[1, 0], [0, -1]], dtype=complex)
        I2 = np.eye(2, dtype=complex)

        # matrizes Dirac 4x4
        self.alpha_x = np.block([[np.zeros((2,2)), sx],
                                 [sx, np.zeros((2,2))]])

        self.alpha_y = np.block([[np.zeros((2,2)), sy],
                                 [sy, np.zeros((2,2))]])

        self.alpha_z = np.block([[np.zeros((2,2)), sz],
                                 [sz, np.zeros((2,2))]])

        self.beta = np.block([[I2, np.zeros((2,2))],
                              [np.zeros((2,2)), -I2]])

        # gamma^0 = beta
        self.gamma0 = self.beta

        # gamma^i = beta * alpha_i
        self.gamma1 = self.beta @ self.alpha_x
        self.gamma2 = self.beta @ self.alpha_y
        self.gamma3 = self.beta @ self.alpha_z

    def apply_matrix(self, M, psi):
        """
        Aplica matriz 4x4 em spinor 4-componentes.
        psi shape: (4, Nx, Ny, Nz)
        """
        out = np.zeros_like(psi, dtype=complex)
        for i in range(4):
            out[i] = sum(M[i,j] * psi[j] for j in range(4))
        return out


# ================================================================
# Operadores Gauge U(1)
# ================================================================

class GaugeU1Operators:
    """
    Operadores para gauge U(1):
      - covariant gradient
      - covariant laplacian
      - gauge phase
    """

    def __init__(self, fft):
        self.fft = fft

    def gauge_phase(self, A0, dt):
        """
        Fase temporal: exp(-i A0 dt)
        """
        return np.exp(-1j * A0 * dt)

    def covariant_gradient(self, psi, Ax, Ay, Az):
        """
        ∇ψ - i A ψ
        """
        dx, dy, dz = self.fft.gradient(psi)
        return dx - 1j*Ax*psi, dy - 1j*Ay*psi, dz - 1j*Az*psi

    def covariant_laplacian(self, psi, Ax, Ay, Az):
        """
        (∇ - iA)^2 ψ
        """
        dx, dy, dz = self.covariant_gradient(psi, Ax, Ay, Az)
        return self.fft.divergence(dx, dy, dz)


# ================================================================
# Estruturas base para operadores Lindblad
# ================================================================

class LindbladOperators:
    """
    Estrutura base para operadores Lindblad:
      - L psi
      - L† L psi
      - dissipação geral
    """

    def __init__(self):
        pass

    def apply_L(self, L, psi):
        """
        Aplica operador L (função ou matriz).
        """
        return L(psi)

    def apply_LdagL(self, L, psi):
        """
        Aplica L† L psi.
        """
        return L(L(psi))

    def dissipator(self, L, psi):
        """
        D[psi] = L psi - 1/2 L†L psi
        """
        return L(psi) - 0.5 * self.apply_LdagL(L, psi)

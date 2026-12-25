import math
import numpy as np
import cmath


# ============================================================
# SECTION 1 — CONSTANTES FÍSICAS FUNDAMENTAIS
# ============================================================

C = 299_792_458
PI = math.pi
HBAR = 1.054571817e-34
QE = 1.602176634e-19


class PhotonicConstants:
    def __init__(self):
        self.c = C
        self.pi = PI
        self.hbar = HBAR
        self.qe = QE

    def summary(self):
        return {
            "c": self.c,
            "pi": self.pi,
            "hbar": self.hbar,
            "qe": self.qe
        }


# ============================================================
# SECTION 2 — MODOS GUIADOS EM FIBRA HOLLOW-CORE
# ============================================================

class HollowCoreModes:
    """
    Modela modos HE, EH, TE, TM em fibra hollow-core.
    """

    def __init__(self, radius_um=30, lambda_nm=1550):
        self.radius = radius_um * 1e-6
        self.lambda_nm = lambda_nm
        self.k0 = 2 * PI / (lambda_nm * 1e-9)

    def he_mode(self, m, n):
        return self.k0 * math.sqrt(1 - (m / (n + 1))**2)

    def te_mode(self, m):
        return self.k0 * math.sqrt(1 - (m / 10)**2)

    def tm_mode(self, m):
        return self.k0 * math.sqrt(1 - (m / 12)**2)

    def dispersion(self):
        return {
            "HE11": self.he_mode(1, 1),
            "TE01": self.te_mode(1),
            "TM01": self.tm_mode(1)
        }


# ============================================================
# SECTION 3 — DISPERSÃO CROMÁTICA E GVD
# ============================================================

class ChromaticDispersion:
    """
    Dispersão cromática e GVD para fibra hollow-core.
    """

    def __init__(self, lambda_nm=1550, n_eff=1.01):
        self.lambda_nm = lambda_nm
        self.n_eff = n_eff

    def beta(self):
        return (2 * PI * self.n_eff) / (self.lambda_nm * 1e-9)

    def beta1(self):
        return self.n_eff / C

    def beta2(self):
        return (self.lambda_nm * 1e-9)**2 / (2 * PI * C)

    def gvd(self):
        return self.beta2()

    def info(self):
        return {
            "beta": self.beta(),
            "beta1": self.beta1(),
            "beta2": self.beta2(),
            "GVD": self.gvd()
        }


# ============================================================
# SECTION 4 — NÃO-LINEARIDADES ÓPTICAS (KERR, SPM, XPM)
# ============================================================

class NonlinearOptics:
    """
    Efeitos não-lineares: Kerr, SPM, XPM.
    """

    def __init__(self, n2=2.6e-20, Aeff=80e-12):
        self.n2 = n2
        self.Aeff = Aeff

    def gamma(self, lambda_nm):
        return (2 * PI * self.n2) / (lambda_nm * 1e-9 * self.Aeff)

    def spm(self, power_w, length_m, lambda_nm):
        return self.gamma(lambda_nm) * power_w * length_m

    def xpm(self, p1, p2, length_m, lambda_nm):
        return 2 * self.gamma(lambda_nm) * p1 * p2 * length_m

    def info(self, lambda_nm):
        return {
            "gamma": self.gamma(lambda_nm)
        }


# ============================================================
# SECTION 5 — PULSOS ULTRARRÁPIDOS (SOLITONS)
# ============================================================

class SolitonDynamics:
    """
    Dinâmica de solitons em fibra hollow-core.
    """

    def __init__(self, beta2, gamma):
        self.beta2 = beta2
        self.gamma = gamma

    def soliton_order(self, power_w, t0):
        return math.sqrt(power_w * self.gamma * t0**2 / abs(self.beta2))

    def soliton_phase(self, z):
        return z * self.gamma

    def info(self, power_w, t0):
        return {
            "N": self.soliton_order(power_w, t0)
        }


# ============================================================
# SECTION 6 — EQUAÇÕES DE PROPAGAÇÃO (NLSE)
# ============================================================

class NLSEPropagator:
    """
    Resolve a equação de Schrödinger não-linear (NLSE)
    para pulsos ópticos em fibra hollow-core.
    """

    def __init__(self, beta2, gamma, dz=0.1):
        self.beta2 = beta2
        self.gamma = gamma
        self.dz = dz

    def propagate(self, pulse):
        spectrum = np.fft.fft(pulse)
        w = np.fft.fftfreq(len(pulse))

        dispersion = np.exp(-1j * self.beta2 * (w**2) * self.dz / 2)
        nonlinear = np.exp(1j * self.gamma * np.abs(pulse)**2 * self.dz)

        out = np.fft.ifft(spectrum * dispersion)
        out = out * nonlinear
        out = np.fft.fft(out) * dispersion
        return np.fft.ifft(out)


# ============================================================
# SECTION 7 — INTERAÇÃO COM IA FOTÔNICA
# ============================================================

class PhotonicAIInteraction:
    """
    Interação entre pulsos fotônicos e matriz AI fotônica.
    """

    def __init__(self, ai_matrix):
        self.ai_matrix = ai_matrix

    def modulate_pulse(self, pulse):
        mod = np.abs(self.ai_matrix.forward(np.array([pulse[0], pulse[-1]])))
        return pulse * (1 + mod[0])

    def info(self):
        return {
            "ai_layers": self.ai_matrix.layers
        }


# ============================================================
# SECTION 8 — MODELO QUÂNTICO DE FÓTONS
# ============================================================

class QuantumPhotonModel:
    """
    Modelo quântico simplificado para fótons em fibra hollow-core.
    """

    def __init__(self, lambda_nm=1550):
        self.lambda_nm = lambda_nm
        self.energy = (HBAR * 2 * PI * C) / (lambda_nm * 1e-9)

    def annihilation(self, n):
        return math.sqrt(n)

    def creation(self, n):
        return math.sqrt(n + 1)

    def info(self):
        return {
            "energy": self.energy
        }

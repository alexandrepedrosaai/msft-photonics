import numpy as np
import math
import cmath


# ============================================================
# SECTION 1 — QUANTUM PHOTON STATES
# ============================================================

class PhotonState:
    """
    Representa estados quânticos de fótons:
    - Fock |n>
    - Coerente |α>
    - Squeezed |ξ>
    """

    def __init__(self, n=0, alpha=0+0j, xi=0+0j):
        self.n = n
        self.alpha = alpha
        self.xi = xi

    def fock(self):
        return np.sqrt(self.n)

    def coherent(self):
        return np.exp(-abs(self.alpha)**2 / 2) * np.array([
            self.alpha**k / math.sqrt(math.factorial(k)) for k in range(20)
        ])

    def squeezed(self):
        r = abs(self.xi)
        phi = cmath.phase(self.xi)
        return np.array([
            (math.exp(-1j * phi) * math.tanh(r))**k / math.sqrt(math.factorial(k))
            for k in range(20)
        ])

    def info(self):
        return {
            "Fock": self.fock(),
            "Coherent": self.coherent()[0],
            "Squeezed": self.squeezed()[0]
        }


# ============================================================
# SECTION 2 — QUANTUM OPERATORS (a, a†, n)
# ============================================================

class PhotonOperators:
    """
    Operadores quânticos:
    - a (aniquilação)
    - a† (criação)
    - n = a† a (número)
    """

    def __init__(self, dim=20):
        self.dim = dim
        self.a = np.zeros((dim, dim), dtype=complex)
        self.adag = np.zeros((dim, dim), dtype=complex)

        for n in range(1, dim):
            self.a[n-1, n] = np.sqrt(n)
            self.adag[n, n-1] = np.sqrt(n)

        self.n_op = self.adag @ self.a

    def info(self):
        return {
            "a": self.a,
            "adag": self.adag,
            "n": self.n_op
        }


# ============================================================
# SECTION 3 — ULTRAFAST PULSE DYNAMICS
# ============================================================

class PulseDynamics:
    """
    Dinâmica de pulsos ultrarrápidos:
    - Gaussian pulses
    - Chirped pulses
    - Phase modulation
    """

    def __init__(self, t_window=10e-12, samples=2048):
        self.t = np.linspace(-t_window, t_window, samples)

    def gaussian(self, t0, width):
        return np.exp(-(self.t - t0)**2 / (2 * width**2))

    def chirped(self, t0, width, chirp):
        return np.exp(-(self.t - t0)**2 / (2 * width**2)) * np.exp(1j * chirp * self.t**2)

    def phase_mod(self, pulse, phi):
        return pulse * np.exp(1j * phi)

    def info(self):
        return {
            "t_samples": len(self.t)
        }


# ============================================================
# SECTION 4 — PHOTONIC AI INTERACTION (MZI + Neural Photonics)
# ============================================================

class PhotonicAINetwork:
    """
    Rede fotônica neural:
    - Mach-Zehnder layers
    - Phase shifters
    - Amplitude modulators
    """

    def __init__(self, layers=6):
        self.layers = layers
        self.theta = np.random.rand(layers)
        self.phi = np.random.rand(layers)

    def mzi(self, theta, phi):
        return np.array([
            [np.exp(1j*phi)*np.cos(theta), np.sin(theta)],
            [-np.sin(theta), np.exp(-1j*phi)*np.cos(theta)]
        ])

    def forward(self, vec):
        out = vec
        for i in range(self.layers):
            out = self.mzi(self.theta[i], self.phi[i]).dot(out)
        return out

    def modulate_pulse(self, pulse):
        mod = abs(self.forward(np.array([pulse[0], pulse[-1]]))[0])
        return pulse * (1 + mod)

    def info(self):
        return {
            "layers": self.layers,
            "theta": self.theta,
            "phi": self.phi
        }


# ============================================================
# SECTION 5 — MAJORANA TOPOLOGY APPLIED TO PHOTONICS
# ============================================================

class MajoranaPhotonCoupling:
    """
    Modelo teórico de acoplamento Majorana–fóton:
    - γ_i acopla ao modo fotônico via operador de paridade
    - Hamiltoniano topológico acoplado ao campo óptico
    """

    def __init__(self):
        self.gamma = [i for i in range(4)]

    def parity(self, photon_state):
        return (-1)**photon_state.n

    def braid_effect(self, photon_state, i, j):
        p = self.parity(photon_state)
        return f"MajoranaBraid({i},{j})_Parity({p})"

    def hamiltonian(self, photon_state):
        return photon_state.n * 0.001 + 0.002 * self.parity(photon_state)

    def info(self):
        return {
            "gamma_ops": self.gamma
        }


# ============================================================
# SECTION 6 — FULL QUANTUM PHOTONIC EVOLUTION
# ============================================================

class QuantumPhotonicEvolution:
    """
    Evolução quântica completa:
    - NLSE-like propagation
    - Quantum operators
    - AI modulation
    - Majorana coupling
    """

    def __init__(self):
        self.ops = PhotonOperators()
        self.ai = PhotonicAINetwork()
        self.majorana = MajoranaPhotonCoupling()
        self.pulse_engine = PulseDynamics()

    def evolve(self, photon_state, steps=10):
        pulse = self.pulse_engine.gaussian(0, 2e-12)
        history = []

        for s in range(steps):
            pulse = self.ai.modulate_pulse(pulse)
            braid = self.majorana.braid_effect(photon_state, 0, 1)
            h = self.majorana.hamiltonian(photon_state)

            photon_state.n = max(0, photon_state.n + int(np.random.rand() > 0.7))

            history.append({
                "step": s,
                "pulse_energy": float(np.sum(abs(pulse))),
                "majorana": braid,
                "hamiltonian": h,
                "photon_n": photon_state.n
            })

        return history

    def info(self):
        return {
            "operators_dim": self.ops.dim,
            "ai_layers": self.ai.layers
        }

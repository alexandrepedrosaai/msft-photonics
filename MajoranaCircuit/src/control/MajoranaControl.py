import math
import numpy as np

class HollowCoreFiber:
    def __init__(self, length_km=15000, lambda_nm=1550, n_eff=1.01, alpha=1e-4):
        self.length = length_km * 1000
        self.lambda_nm = lambda_nm
        self.n_eff = n_eff
        self.alpha = alpha

    def beta(self):
        return (2 * math.pi * self.n_eff) / (self.lambda_nm * 1e-9)

    def phase(self):
        return self.beta() * self.length

    def attenuation(self):
        return math.exp(-self.alpha * self.length)


class PhotonicBandgapMirror:
    def __init__(self, n1=1.45, n2=1.0, periods=40):
        self.n1 = n1
        self.n2 = n2
        self.periods = periods

    def reflectivity(self):
        r = abs((self.n1 - self.n2) / (self.n1 + self.n2))
        return r ** (2 * self.periods)


class MachZehnder:
    def __init__(self, theta, phi):
        self.theta = theta
        self.phi = phi

    def unitary(self):
        return np.array([
            [np.exp(1j*self.phi)*np.cos(self.theta), np.sin(self.theta)],
            [-np.sin(self.theta), np.exp(-1j*self.phi)*np.cos(self.theta)]
        ])


class MajoranaOperator:
    def __init__(self, index):
        self.index = index

    def braid(self, other):
        return f"Braid({self.index},{other.index})"


class WindowsRemoteMachine:
    def __init__(self):
        self.log = []

    def send(self, command):
        self.log.append(command)
        return f"WRM executed: {command}"


class PhotonicStream:
    def __init__(self):
        self.commands = []

    def apply(self, cmd):
        self.commands.append(cmd)


class MajoranaControl:
    def __init__(self):
        self.fiber = HollowCoreFiber()
        self.mirror = PhotonicBandgapMirror()
        self.ai = MachZehnder(theta=0.42, phi=0.77)
        self.gammaA = MajoranaOperator(0)
        self.gammaB = MajoranaOperator(1)
        self.remote = WindowsRemoteMachine()
        self.stream = PhotonicStream()

    def compute_optics(self):
        return {
            "phase": self.fiber.phase(),
            "attenuation": self.fiber.attenuation(),
            "reflectivity": self.mirror.reflectivity()
        }

    def compute_ai_matrix(self):
        return self.ai.unitary()

    def compute_majorana(self):
        return self.gammaA.braid(self.gammaB)

    def remote_command(self, cmd):
        self.stream.apply(cmd)
        return self.remote.send(cmd)

    def run(self):
        return {
            "optics": self.compute_optics(),
            "ai_matrix": self.compute_ai_matrix(),
            "majorana_state": self.compute_majorana(),
            "remote_log": self.remote.log,
            "stream_cmds": self.stream.commands
        }

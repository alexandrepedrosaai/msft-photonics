import numpy as np

class MachZehnder:
    def __init__(self, theta, phi):
        self.theta = theta
        self.phi = phi

    def unitary(self):
        return np.array([
            [np.exp(1j*self.phi)*np.cos(self.theta), np.sin(self.theta)],
            [-np.sin(self.theta), np.exp(-1j*self.phi)*np.cos(self.theta)]
        ])

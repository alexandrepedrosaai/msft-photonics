class BrainwaveFPGA:
    def __init__(self, model_path):
        import onnxruntime as ort
        self.session = ort.InferenceSession(model_path, providers=["BrainwaveExecutionProvider"])

    def run_kernel(self, psi_np):
        return self.session.run(None, {"input": psi_np})[0]
      psi_fpga = fpga.run_kernel(cp.asnumpy(self.psi))
self.psi = cp.asarray(psi_fpga)
from bonsai_api import SimulatorSession

class BonsaiNLSEWrapper:
    def __init__(self, sim):
        self.sim = sim

    def get_state(self):
        return {"norm": float(cp.sum(cp.abs(self.sim.psi)**2))}

    def step(self, action):
        # Bonsai action could modify potential, nonlinearity, etc.
        self.sim.V += action["deltaV"]
        self.sim.step()
        return self.get_state()

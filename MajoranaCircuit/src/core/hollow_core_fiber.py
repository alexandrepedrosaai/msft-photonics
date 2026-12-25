class HollowCoreFiber:
    def __init__(self, length_km, lambda_nm=1550, n_eff=1.01, alpha=0.0001):
        self.length = length_km * 1000
        self.lambda_nm = lambda_nm
        self.n_eff = n_eff
        self.alpha = alpha

    def propagation_constant(self):
        return (2 * 3.1415926535 * self.n_eff) / (self.lambda_nm * 1e-9)

    def phase(self):
        return self.propagation_constant() * self.length

    def attenuation(self):
        return pow(2.718281828, -self.alpha * self.length)

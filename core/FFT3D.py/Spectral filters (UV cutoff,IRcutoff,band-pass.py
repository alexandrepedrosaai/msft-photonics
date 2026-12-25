  # ------------------------------------------------------------
    # Filtros espectrais
    # ------------------------------------------------------------

    def filter_uv(self, psi, kmax):
        psi_k = self.fft(psi)
        mask = self.K2 < kmax**2
        return self.ifft(psi_k * mask)

    def filter_ir(self, psi, kmin):
        psi_k = self.fft(psi)
        mask = self.K2 > kmin**2
        return self.ifft(psi_k * mask)

    def filter_band(self, psi, kmin, kmax):
        psi_k = self.fft(psi)
        mask = (self.K2 > kmin**2) & (self.K2 < kmax**2)
        return self.ifft(psi_k * mask)

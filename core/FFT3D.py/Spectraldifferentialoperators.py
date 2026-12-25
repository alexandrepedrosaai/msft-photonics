on

Copiar
    # ------------------------------------------------------------
    # Operadores diferenciais via FFT
    # ------------------------------------------------------------

    def gradient(self, psi):
        psi_k = self.fft(psi)
        dx = self.ifft(1j * self.KX * psi_k)
        dy = self.ifft(1j * self.KY * psi_k)
        dz = self.ifft(1j * self.KZ * psi_k)
        return dx, dy, dz

    def laplacian(self, psi):
        psi_k = self.fft(psi)
        return self.ifft(-self.K2 * psi_k)

    def divergence(self, Fx, Fy, Fz):
        Fx_k = self.fft(Fx)
        Fy_k = self.fft(Fy)
        Fz_k = self.fft(Fz)
        div_k = 1j*self.KX*Fx_k + 1j*self.KY*Fy_k + 1j*self.KZ*Fz_k
        return self.ifft(div_k)

    def curl(self, Fx, Fy, Fz):
        Fx_k = self.fft(Fx)
        Fy_k = self.fft(Fy)
        Fz_k = self.fft(Fz)

        cx = self.ifft(1j*self.KY*Fz_k - 1j*self.KZ*Fy_k)
        cy = self.ifft(1j*self.KZ*Fx_k - 1j*self.KX*Fz_k)
        cz = self.ifft(1j*self.KX*Fy_k - 1j*self.KY*Fx_k)

        return cx, cy, cz

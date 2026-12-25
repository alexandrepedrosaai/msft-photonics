 # ------------------------------------------------------------
    # Convolução via FFT
    # ------------------------------------------------------------

    def convolve(self, psi, kernel):
        psi_k = self.fft(psi)
        ker_k = self.fft(kernel)
        return self.ifft(psi_k * ker_k)

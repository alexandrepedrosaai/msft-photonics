 # ------------------------------------------------------------
    # Modos TE/TM
    # ------------------------------------------------------------

    def mode_TE(self, Fx, Fy, Fz):
        """
        Projeta campo vetorial no modo transversal elétrico (TE):
            k · E = 0
        """
        divE = self.divergence(Fx, Fy, Fz)
        Fx_te = Fx - self.ifft(self.fft(divE) * self.KX / self.K2)
        Fy_te = Fy - self.ifft(self.fft(divE) * self.KY / self.K2)
        Fz_te = Fz - self.ifft(self.fft(divE) * self.KZ / self.K2)
        return Fx_te, Fy_te, Fz_te

    def mode_TM(self, Fx, Fy, Fz):
        """
        Projeta campo vetorial no modo transversal magnético (TM):
            k × E ≠ 0
        """
        cx, cy, cz = self.curl(Fx, Fy, Fz)
        return cx, cy, cz

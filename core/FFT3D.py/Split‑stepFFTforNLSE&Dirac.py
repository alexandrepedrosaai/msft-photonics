    # ------------------------------------------------------------
    # Split-step FFT evolution
    # ------------------------------------------------------------

    def split_step_linear(self, psi, dt, beta):
        """
        Evolução linear:
            exp(-i dt β K² / 2)
        """
        psi_k = self.fft(psi)
        disp = np.exp(-1j * dt * beta * self.K2 / 2)
        return self.ifft(psi_k * disp)

    def split_step_dirac(self, psi_spinor, dt, mass):
        """
        Evolução linear Dirac:
            psi -> exp(-i dt H_Dirac) psi
        onde H_Dirac = α·p + β m
        """
        px = self.KX
        py = self.KY
        pz = self.KZ

        # matriz 4x4 de evolução espectral
        # (estrutura fornecida para implementação)
        # U = exp(-i dt (α·p + β m))
        # psi_spinor é um array shape (4, Nx, Ny, Nz)

        psi_k = np.array([self.fft(psi_spinor[i]) for i in range(4)])

        # placeholder para implementação da matriz Dirac
        # (você implementa a multiplicação espectral)
        psi_k_new = psi_k  # substitua pela evolução Dirac

        return np.array([self.ifft(psi_k_new[i]) for i in range(4)])

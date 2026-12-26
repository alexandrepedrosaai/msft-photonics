// native/cpp/include/engine.hpp
// Public header for NLSE‑Lindblad C++ engine
#pragma once

#include <vector>
#include <complex>
#include <string>
#include <functional>

// ============================================================
// Types
// ============================================================

using cplx = std::complex<double>;

// ============================================================
// Lindblad Operator
// ============================================================

struct LindbladOp {
    std::string name;
    double rate;
    std::function<void(std::vector<cplx>&)> kernel;

    LindbladOp(const std::string& n,
               double r,
               std::function<void(std::vector<cplx>&)> k)
        : name(n), rate(r), kernel(k) {}
};

// ============================================================
// CPU NLSE‑Lindblad Engine (forward declaration)
// ============================================================

class NLSE3D_Lindblad_CPU {
public:
    NLSE3D_Lindblad_CPU(int nx, int ny, int nz,
                        double dx, double dy, double dz,
                        double dt);

    ~NLSE3D_Lindblad_CPU();

    void initialize_gaussian(double width);
    void add_lindblad(const LindbladOp& op);

    void step(double g = 1.0);
    double energy() const;

private:
    int nx, ny, nz;
    double dx, dy, dz, dt;

    std::vector<cplx> psi;
    std::vector<double> V;

    std::vector<LindbladOp> lindblad_ops;

    // FFTW buffers
    std::vector<cplx> fft_buf;
    void* forward_plan;
    void* inverse_plan;

    inline size_t idx(int x, int y, int z) const;

    void apply_potential(double g);
    void apply_kinetic(double mass = 1.0);
    void apply_lindblad();
};

// ============================================================
// Lindblad Operator Factories
// ============================================================

LindbladOp loss_operator(double rate);
LindbladOp phase_damping(double rate);

// ============================================================
// CUDA Engine (forward declaration only)
// ============================================================

class NLSE3D_Lindblad_CUDA {
public:
    NLSE3D_Lindblad_CUDA(int nx, int ny, int nz, double dt);
    ~NLSE3D_Lindblad_CUDA();

    void initialize_gaussian(double width);
    void apply_loss(double rate);
    void step();

private:
    int nx, ny, nz;
    double dt;
    void* d_psi;  // opaque pointer to device memory
};

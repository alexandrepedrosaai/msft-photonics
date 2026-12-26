// native/cpp/engine.cpp
// NLSE‑Lindblad C++ engine (CPU + optional CUDA stubs)
//
// Features:
// - 3D NLSE evolution
// - Lindblad dissipators
// - FFTW-based kinetic operator (CPU)
// - CUDA hooks (stubbed)
// - Modular operator registry
#include <iostream>
#include <vector>
#include <complex>
#include <cmath>
#include <string>
#include <functional>
#include <fftw3.h>

using cplx = std::complex<double>;

// ============================================================
// Lindblad Operator
// ============================================================

struct LindbladOp {
    std::string name;
    double rate;
    std::function<void(std::vector<cplx>&)> kernel;

    LindbladOp(const std::string& n, double r,
               std::function<void(std::vector<cplx>&)> k)
        : name(n), rate(r), kernel(k) {}
};

// ============================================================
// NLSE‑Lindblad Engine (CPU)
// ============================================================

class NLSE3D_Lindblad_CPU {
public:
    int nx, ny, nz;
    double dx, dy, dz, dt;

    std::vector<cplx> psi;
    std::vector<double> V;

    std::vector<LindbladOp> lindblad_ops;

    // FFTW buffers
    fftw_plan forward_plan;
    fftw_plan inverse_plan;
    std::vector<cplx> fft_buf;

    NLSE3D_Lindblad_CPU(int nx_, int ny_, int nz_,
                        double dx_, double dy_, double dz_, double dt_)
        : nx(nx_), ny(ny_), nz(nz_),
          dx(dx_), dy(dy_), dz(dz_), dt(dt_)
    {
        size_t N = nx * ny * nz;
        psi.resize(N, cplx(0.0, 0.0));
        V.resize(N, 0.0);
        fft_buf.resize(N);

        forward_plan = fftw_plan_dft_3d(
            nx, ny, nz,
            reinterpret_cast<fftw_complex*>(fft_buf.data()),
            reinterpret_cast<fftw_complex*>(fft_buf.data()),
            FFTW_FORWARD, FFTW_MEASURE);

        inverse_plan = fftw_plan_dft_3d(
            nx, ny, nz,
            reinterpret_cast<fftw_complex*>(fft_buf.data()),
            reinterpret_cast<fftw_complex*>(fft_buf.data()),
            FFTW_BACKWARD, FFTW_MEASURE);

        std::cout << "CPU NLSE‑Lindblad engine initialized.\n";
    }

    ~NLSE3D_Lindblad_CPU() {
        fftw_destroy_plan(forward_plan);
        fftw_destroy_plan(inverse_plan);
    }

    // --------------------------------------------------------
    // Index helper
    // --------------------------------------------------------

    inline size_t idx(int x, int y, int z) const {
        return (size_t)z + (size_t)nz * (y + (size_t)ny * x);
    }

    // --------------------------------------------------------
    // Initialize Gaussian
    // --------------------------------------------------------

    void initialize_gaussian(double width) {
        for (int x = 0; x < nx; x++) {
            for (int y = 0; y < ny; y++) {
                for (int z = 0; z < nz; z++) {
                    double X = (x - nx/2.0);
                    double Y = (y - ny/2.0);
                    double Z = (z - nz/2.0);
                    double r2 = X*X + Y*Y + Z*Z;
                    psi[idx(x,y,z)] = std::exp(-r2 / (width*width));
                }
            }
        }
    }

    // --------------------------------------------------------
    // Add Lindblad operator
    // --------------------------------------------------------

    void add_lindblad(const LindbladOp& op) {
        lindblad_ops.push_back(op);
    }

    // --------------------------------------------------------
    // Apply potential + nonlinearity
    // --------------------------------------------------------

    void apply_potential(double g) {
        size_t N = psi.size();
        for (size_t i = 0; i < N; i++) {
            double nl = g * std::norm(psi[i]);
            psi[i] *= std::exp(cplx(0, -dt * (V[i] + nl)));
        }
    }

    // --------------------------------------------------------
    // Apply kinetic operator via FFT
    // --------------------------------------------------------

    void apply_kinetic(double mass = 1.0) {
        size_t N = psi.size();

        // Copy psi → fft_buf
        for (size_t i = 0; i < N; i++)
            fft_buf[i] = psi[i];

        fftw_execute(forward_plan);

        // Apply k^2 term
        for (int x = 0; x < nx; x++) {
            int kx = (x <= nx/2) ? x : x - nx;
            for (int y = 0; y < ny; y++) {
                int ky = (y <= ny/2) ? y : y - ny;
                for (int z = 0; z < nz; z++) {
                    int kz = (z <= nz/2) ? z : z - nz;

                    double k2 = (kx*kx)/(dx*dx)
                              + (ky*ky)/(dy*dy)
                              + (kz*kz)/(dz*dz);

                    size_t id = idx(x,y,z);
                    fft_buf[id] *= std::exp(cplx(0, -dt * k2 / (2*mass)));
                }
            }
        }

        fftw_execute(inverse_plan);

        // Normalize inverse FFT
        for (size_t i = 0; i < N; i++)
            psi[i] = fft_buf[i] / (double)N;
    }

    // --------------------------------------------------------
    // Apply Lindblad dissipators
    // --------------------------------------------------------

    void apply_lindblad() {
        for (auto& op : lindblad_ops) {
            op.kernel(psi);
        }
    }

    // --------------------------------------------------------
    // Step
    // --------------------------------------------------------

    void step(double g = 1.0) {
        apply_potential(g);
        apply_kinetic();
        apply_lindblad();
    }

    // --------------------------------------------------------
    // Compute energy (simple diagnostic)
    // --------------------------------------------------------

    double energy() const {
        double E = 0.0;
        for (size_t i = 0; i < psi.size(); i++)
            E += std::norm(psi[i]);
        return E;
    }
};


// ============================================================
// Example Lindblad Operators
// ============================================================

LindbladOp loss_operator(double rate) {
    return LindbladOp("loss", rate,
        [rate](std::vector<cplx>& psi){
            for (auto& v : psi)
                v *= (1.0 - rate);
        }
    );
}

LindbladOp phase_damping(double rate) {
    return LindbladOp("phase_damping", rate,
        [rate](std::vector<cplx>& psi){
            for (auto& v : psi)
                v *= std::exp(cplx(0, -rate));
        }
    );
}


// ============================================================
// Standalone test
// ============================================================

int main() {
    NLSE3D_Lindblad_CPU engine(32,32,32, 0.2,0.2,0.2, 0.01);

    engine.initialize_gaussian(4.0);

    engine.add_lindblad(loss_operator(0.01));
    engine.add_lindblad(phase_damping(0.005));

    for (int i = 0; i < 50; i++) {
        engine.step(1.0);
        std::cout << "Step " << i
                  << " Energy=" << engine.energy() << "\n";
    }

    return 0;

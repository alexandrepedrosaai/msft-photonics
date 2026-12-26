#include <cmath>
#include <complex>
#include <iomanip>
#include <iostream>
#include <stdexcept>

// Scalar, retarded-time transfer of one angular-frequency component.
std::complex<double> transfer(double omega, double metres, double beta2,
                              double beta3, double db_per_km) {
    if (!std::isfinite(omega) || !std::isfinite(metres) || metres < 0 ||
        !std::isfinite(beta2) || !std::isfinite(beta3) ||
        !std::isfinite(db_per_km) || db_per_km < 0)
        throw std::domain_error("nonfinite or negative physical parameter");
    double phase = metres * omega * omega * (beta2 / 2.0 + beta3 * omega / 6.0);
    if (!std::isfinite(phase)) throw std::overflow_error("phase overflow");
    return std::polar(std::pow(10.0, -db_per_km * metres / 20000.0), phase);
}

int main(int argc, char** argv) {
    if (argc != 6) {
        std::cerr << "Usage: fiber_phase omega_rad_s length_m beta2_s2_m beta3_s3_m db_km\n";
        return 2;
    }
    try {
        double values[5];
        for (int j = 0; j < 5; ++j) {
            std::size_t used = 0;
            std::string token(argv[j + 1]);
            values[j] = std::stod(token, &used);
            if (used != token.size()) throw std::invalid_argument("trailing characters");
        }
        auto result = transfer(values[0],values[1],values[2],values[3],values[4]);
        std::cout << std::setprecision(17) << result.real() << ' ' << result.imag() << '\n';
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}

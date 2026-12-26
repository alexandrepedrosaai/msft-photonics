#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
int main(int argc, char* argv[]) {
    if (argc != 3) return 2;
    try {
        std::size_t a = 0, b = 0;
        const double length = std::stod(argv[1], &a), index = std::stod(argv[2], &b);
        if (a != std::string(argv[1]).size() || b != std::string(argv[2]).size()) return 2;
        if (!std::isfinite(length) || !std::isfinite(index) || length < 0 || index < 1) return 2;
        std::cout << std::setprecision(17) << length / 299792458.0 * index << '\n';
    } catch (const std::exception&) { return 2; }
}

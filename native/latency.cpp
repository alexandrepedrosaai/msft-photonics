#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>

static double decimal(const std::string& input) {
    std::size_t consumed{};
    const auto number = std::stod(input, &consumed);
    if (consumed != input.size() || !std::isfinite(number)) throw std::invalid_argument("Invalid decimal");
    return number;
}
int main(int argc, char** argv) {
    if (argc != 3) {
        std::cerr << "Usage: latency distance_km group_index\n";
        return 2;
    }
    try {
        const auto km = decimal(argv[1]);
        const auto index = decimal(argv[2]);
        if (km <= 0 || km > 50000 || index < 1 || index > 3) throw std::out_of_range("Outside model domain");
        std::cout << std::setprecision(17) << km * 1e6 * index / 299792458.0 << '\n';
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 2;
    }
}

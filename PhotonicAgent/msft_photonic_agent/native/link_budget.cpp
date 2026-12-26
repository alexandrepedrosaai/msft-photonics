#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>

namespace {
constexpr double light_speed_m_s = 299792458.0;
constexpr double max_exact_integer = 9007199254740991.0;
struct Input { double metres, index, db_km, lanes, lane_bps, bits; };
struct Output { double vacuum, propagation, serialization, loss, completion, power; };

double number(const char* value) {
    std::size_t consumed = 0;
    const std::string text(value);
    const double parsed = std::stod(text, &consumed);
    if (consumed != text.size() || !std::isfinite(parsed)) {
        throw std::invalid_argument("Expected finite numeric arguments without unit suffixes");
    }
    return parsed;
}

bool integer(double value) {
    return value >= 0 && value <= max_exact_integer && std::floor(value) == value;
}

Output budget(const Input& p) {
    if (p.metres < 0 || p.index < 1 || p.db_km < 0 || p.lane_bps <= 0 ||
        p.lanes < 1 || !integer(p.lanes) || !integer(p.bits)) {
        throw std::domain_error("Invalid link inputs");
    }
    const auto bits = static_cast<unsigned long long>(p.bits);
    const auto lanes = static_cast<unsigned long long>(p.lanes);
    const auto busiest = bits / lanes + static_cast<unsigned long long>(bits % lanes != 0);
    const double vacuum = p.metres / light_speed_m_s;
    const double propagation = vacuum * p.index;
    const double serialization = static_cast<double>(busiest) / p.lane_bps;
    const double loss = (p.metres / 1000.0) * p.db_km;
    const double completion = propagation + serialization;
    if (!std::isfinite(loss) || !std::isfinite(completion)) throw std::overflow_error("Non-finite result");
    return {vacuum, propagation, serialization, loss, completion, std::pow(10, -loss / 10)};
}

void print_json(const Output& b) {
    std::cout << std::setprecision(std::numeric_limits<double>::max_digits10)
              << "{\"vacuum_floor_s\":" << b.vacuum << ",\"propagation_s\":" << b.propagation
              << ",\"serialization_s\":" << b.serialization << ",\"unrepeatered_loss_db\":" << b.loss
              << ",\"link_completion_s\":" << b.completion << ",\"power_transmission\":" << b.power << "}\n";
}
}

int main(int argc, char* argv[]) {
    if (argc != 7) {
        std::cerr << "Usage: link-budget METRES GROUP_INDEX DB_PER_KM LANES BITS_PER_SECOND PAYLOAD_BITS\n";
        return 2;
    }
    try {
        print_json(budget({number(argv[1]), number(argv[2]), number(argv[3]),
                           number(argv[4]), number(argv[5]), number(argv[6])}));
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 2;
    }
}

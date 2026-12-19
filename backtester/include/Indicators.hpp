#pragma once

#include <span>
#include "Market.hpp"

namespace Indicators
{
    std::unordered_map<std::string, float> SMA(std::unordered_map<std::string, std::span<const PriceRecord>> prices, int period);
    std::unordered_map<std::string, float> EMA(std::unordered_map<std::string, std::span<const PriceRecord>> prices, int period);
    std::unordered_map<std::string, float> RSI(std::unordered_map<std::string, std::span<const PriceRecord>> prices, int period);
}
#include "Indicators.hpp"
#include <unordered_map>

std::unordered_map<std::string, float> Indicators::SMA(std::unordered_map<std::string, std::span<const PriceRecord>> prices, int period)
{
    std::unordered_map<std::string, float> SMA_map;

    for (const auto &[name, stock] : prices)
    {
        float sum = 0;
        for (size_t i = stock.size() - period - 1; i < stock.size(); i++)
        {
            sum += stock[i].close;
        }
        SMA_map[name] = sum / period;
    }

    return SMA_map;
}

std::unordered_map<std::string, float> Indicators::EMA(std::unordered_map<std::string, std::span<const PriceRecord>> prices, int period)
{
    std::unordered_map<std::string, float> EMA_map;

    if (period <= 0)
        throw std::invalid_argument("Invalid EMA period");

    float alpha = 2.0f / (period + 1);

    for (const auto &[name, stock] : prices)
    {
        if (period <= 0)
            throw std::invalid_argument("Invalid EMA period");

        size_t n = static_cast<size_t>(period);

        if (stock.size() < n)
            continue;

        float ema = 0.0f;

        // Initial SMA
        for (int i = 0; i < period; i++)
            ema += stock[i].close;

        ema /= period;

        // Calculate remaining EMA values
        for (size_t i = period; i < stock.size(); i++)
        {
            ema = alpha * stock[i].close + (1.0f - alpha) * ema;
        }

        EMA_map[name] = ema;
    }

    return EMA_map;
}

// std::unordered_map<std::string, float> Indicators::RSI(std::unordered_map<std::string, std::span<const PriceRecord>> prices, int period)
// {
//     std::unordered_map<std::string, float> SMA_map;

//     for (const auto &[name, stock] : prices)
//     {
//         float sum = 0;
//         for (size_t i = stock.size() - period - 1; i < stock.size(); i++)
//         {
//             sum += stock[i].close;
//         }
//         SMA_map[name] = sum / period;
//     }
// }
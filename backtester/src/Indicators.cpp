#include "Indicators.hpp"
#include <unordered_map>

std::unordered_map<std::string, float> Indicators::SMA(std::unordered_map<std::string, std::span<const PriceRecord>> prices, int period)
{
    std::unordered_map<std::string, float> SMA_map;

    if (period <= 0)
        throw std::invalid_argument("Invalid SMA period");

    for (const auto &[name, stock] : prices)
    {
        size_t n = static_cast<size_t>(period);

        if (stock.size() < n)
            continue;

        float sum = 0;
        for (size_t i = stock.size() - n; i < stock.size(); i++)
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

std::unordered_map<std::string, float> Indicators::RSI(std::unordered_map<std::string, std::span<const PriceRecord>> prices, int period)
{
    std::unordered_map<std::string, float> RSI_map;

    if (period <= 0)
        throw std::invalid_argument("Invalid RSI period");

    for (const auto &[name, stock] : prices)
    {
        size_t n = static_cast<size_t>(period);

        if (stock.size() < n + 1)
            continue;

        float avgGain = 0.0f;
        float avgLoss = 0.0f;

        // Initial averages over the first `period` price changes
        for (size_t i = 1; i <= n; i++)
        {
            float change = stock[i].close - stock[i - 1].close;
            if (change > 0)
                avgGain += change;
            else
                avgLoss -= change;
        }
        avgGain /= period;
        avgLoss /= period;

        // Wilder smoothing for the remaining bars
        for (size_t i = n + 1; i < stock.size(); i++)
        {
            float change = stock[i].close - stock[i - 1].close;
            float gain = change > 0 ? change : 0.0f;
            float loss = change < 0 ? -change : 0.0f;

            avgGain = (avgGain * (period - 1) + gain) / period;
            avgLoss = (avgLoss * (period - 1) + loss) / period;
        }

        if (avgLoss == 0.0f)
            RSI_map[name] = (avgGain == 0.0f) ? 50.0f : 100.0f;
        else
            RSI_map[name] = 100.0f - 100.0f / (1.0f + avgGain / avgLoss);
    }

    return RSI_map;
}

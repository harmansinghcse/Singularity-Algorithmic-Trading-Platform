
#include "Strategy.hpp"

// SMA Crossover: 10-day and 30-day
std::vector<order> SMAStrategy::makeDecision(
    const std::unordered_map<std::string, std::span<const PriceRecord>> &market,
    const std::unordered_map<std::string, float> &todayPrices,
    const Portfolio &portfolio)
{
    constexpr int SHORT = 10;
    constexpr int LONG = 30;
    constexpr int QUANTITY = 1;

    std::vector<order> result;

    auto shortNow = Indicators::SMA(market, SHORT);
    auto longNow = Indicators::SMA(market, LONG);

    auto previousMarket = market;

    for (auto &[name, prices] : previousMarket)
    {
        if (prices.size() > 0)
            prices = prices.first(prices.size() - 1);
    }

    auto shortPrev = Indicators::SMA(previousMarket, SHORT);
    auto longPrev = Indicators::SMA(previousMarket, LONG);

    const auto &holdings = portfolio.getHoldings();

    for (const auto &[name, prices] : market)
    {
        if (!shortNow.contains(name) || !longNow.contains(name) ||
            !shortPrev.contains(name) || !longPrev.contains(name))
            continue;

        bool bullish =
            shortPrev.at(name) <= longPrev.at(name) &&
            shortNow.at(name) > longNow.at(name);

        bool bearish =
            shortPrev.at(name) >= longPrev.at(name) &&
            shortNow.at(name) < longNow.at(name);

        auto it = holdings.find(name);

        if (bullish && it == holdings.end())
            result.push_back({name, QUANTITY, Type::BUY});

        else if (bearish && it != holdings.end() && it->second > 0)
            result.push_back({name, it->second, Type::SELL});
    }

    return result;
}

// EMA Crossover: 10-day and 30-day
std::vector<order> EMAStrategy::makeDecision(
    const std::unordered_map<std::string, std::span<const PriceRecord>> &market,
    const std::unordered_map<std::string, float> &todayPrices,
    const Portfolio &portfolio)
{
    constexpr int SHORT = 10;
    constexpr int LONG = 30;
    constexpr int QUANTITY = 1;

    std::vector<order> result;

    auto shortNow = Indicators::EMA(market, SHORT);
    auto longNow = Indicators::EMA(market, LONG);

    auto previousMarket = market;

    for (auto &[name, prices] : previousMarket)
    {
        if (prices.size() > 0)
            prices = prices.first(prices.size() - 1);
    }

    auto shortPrev = Indicators::EMA(previousMarket, SHORT);
    auto longPrev = Indicators::EMA(previousMarket, LONG);

    const auto &holdings = portfolio.getHoldings();

    for (const auto &[name, prices] : market)
    {
        if (!shortNow.contains(name) || !longNow.contains(name) ||
            !shortPrev.contains(name) || !longPrev.contains(name))
            continue;

        bool bullish =
            shortPrev.at(name) <= longPrev.at(name) &&
            shortNow.at(name) > longNow.at(name);

        bool bearish =
            shortPrev.at(name) >= longPrev.at(name) &&
            shortNow.at(name) < longNow.at(name);

        auto it = holdings.find(name);

        if (bullish && it == holdings.end())
            result.push_back({name, QUANTITY, Type::BUY});

        else if (bearish && it != holdings.end() && it->second > 0)
            result.push_back({name, it->second, Type::SELL});
    }

    return result;
}

// RSI Mean Reversion: 30 and 70
std::vector<order> RSIStrategy::makeDecision(
    const std::unordered_map<std::string, std::span<const PriceRecord>> &market,
    const std::unordered_map<std::string, float> &todayPrices,
    const Portfolio &portfolio)
{
    constexpr int PERIOD = 14;
    constexpr int QUANTITY = 1;

    std::vector<order> result;

    auto rsiValues = Indicators::RSI(market, PERIOD);

    const auto &holdings = portfolio.getHoldings();

    for (const auto &[name, prices] : market)
    {
        auto rsi = rsiValues.find(name);

        if (rsi == rsiValues.end())
            continue;

        auto it = holdings.find(name);

        if (rsi->second < 30.0f && it == holdings.end())
            result.push_back({name, QUANTITY, Type::BUY});

        else if (rsi->second > 70.0f &&
                 it != holdings.end() && it->second > 0)
            result.push_back({name, it->second, Type::SELL});
    }

    return result;
}

// get name
std::string SMAStrategy::getName() const
{
    return "SMA Strategy";
}
std::string EMAStrategy::getName() const
{
    return "EMA Strategy";
}
std::string RSIStrategy::getName() const
{
    return "RSI Strategy";
}
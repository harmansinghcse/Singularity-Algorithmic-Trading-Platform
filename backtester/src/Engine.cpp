#include "Engine.hpp"

#include <utility>

// Add bot
void Engine::addBot(Bot b)
{
    bots.push_back(std::move(b));
}

// Generate and execute orders
void Engine::runBots(
    const Day day,
    const Date date,
    const std::unordered_map<std::string, std::span<const PriceRecord>> &MarketHistory,
    const std::unordered_map<std::string, float> &TodayPrices)
{

    // Phase 1: Snapshot all portfolios
    for (Bot &b : bots)
        b.portfolio.setHistory(day, date, snapShotType::PRE_TRADE);

    // Phase 2: Generate all orders
    for (Bot &b : bots)
        b.generate_orders(MarketHistory, TodayPrices);

    // Phase 3: Execute orders for every bot
    for (Bot &b : bots)
    {
        execute(b.give_portfolio(), b.give_orders(), TodayPrices);
        b.portfolio.setHistory(day, date, snapShotType::POST_TRADE);
    }
}

// Execute orders
void Engine::execute(
    Portfolio &p,
    const std::vector<order> &orders,
    const std::unordered_map<std::string, float> &TodayPrices)
{
    constexpr float FEE_RATE = 0.001f; // 0.1%

    // Phase 1: Execute SELL orders
    for (const order &o : orders)
    {
        if (o.type != Type::SELL || o.amount <= 0)
            continue;

        auto price = TodayPrices.find(o.name);
        auto holding = p.holdings.find(o.name);

        if (price == TodayPrices.end() ||
            holding == p.holdings.end() ||
            price->second <= 0)
            continue;

        if (holding->second >= o.amount)
        {
            float tradeValue = o.amount * price->second;
            float fee = tradeValue * FEE_RATE;

            holding->second -= o.amount;
            p.cash += tradeValue - fee;

            if (holding->second == 0)
                p.holdings.erase(holding);
        }
    }

    // Phase 2: Execute BUY orders
    for (const order &o : orders)
    {
        if (o.type != Type::BUY || o.amount <= 0)
            continue;

        auto price = TodayPrices.find(o.name);

        if (price == TodayPrices.end() || price->second <= 0)
            continue;

        float tradeValue = o.amount * price->second;
        float fee = tradeValue * FEE_RATE;
        float totalCost = tradeValue + fee;

        if (p.cash >= totalCost)
        {
            p.holdings[o.name] += o.amount;
            p.cash -= totalCost;
        }
    }
}
#include "Engine.hpp"

#include <utility>

// Add bot
void Engine::addBot(Bot b)
{
    bots.push_back(std::move(b));
}

// Generate and execute orders
void Engine::runBots(
    const std::unordered_map<std::string, std::span<const PriceRecord>> &MarketHistory,
    const std::unordered_map<std::string, float> &TodayPrices)
{
    // Phase 1: Generate orders for every bot
    for (Bot &b : bots)
    {
        b.generate_orders(MarketHistory, TodayPrices);
    }

    // Phase 2: Execute orders for every bot
    for (Bot &b : bots)
    {
        // b.portfolio.setHistory();
        execute(b.give_portfolio(), b.give_orders(), TodayPrices);
    }
}

// Execute orders
void Engine::execute(
    Portfolio &p,
    const std::vector<order> &orders, const std::unordered_map<std::string, float> &TodayPrices)
{
    // Phase 1: Execute SELL orders first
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
            holding->second -= o.amount;
            p.cash += o.amount * price->second;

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

        float cost = o.amount * price->second;

        if (p.cash >= cost)
        {
            p.holdings[o.name] += o.amount;
            p.cash -= cost;
        }
    }

    // Phase 3: Calculate portfolio value
    float totalValue = p.cash;

    for (const auto &[name, amount] : p.holdings)
    {
        auto price = TodayPrices.find(name);

        if (price != TodayPrices.end())
        {
            totalValue += amount * price->second;
        }
    }

    // Phase 4: Record portfolio snapshot
    p.setHistory(totalValue);
}

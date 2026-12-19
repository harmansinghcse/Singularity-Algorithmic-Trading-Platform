#include "Engine.hpp"

// Engine constructor
Engine::Engine(std::unordered_map<std::string, std::span<const PriceRecord>> &MarketHistory,
               std::unordered_map<std::string, float> &TodayPrices) : MarketHistory(MarketHistory), TodayPrices(TodayPrices)
{
}

void Engine::addBot(const Bot &b)
{
    bots.emplace_back(b);
}

void Engine::runBots()
{
    for (Bot b : bots)
    {
        this->execute(b.give_portfolio(), b.give_orders());
    }
}

void Engine::execute(Portfolio &p, const std::vector<order> &orders)
{

    // Execute sell orders first
    for (const order &o : orders)
    {
        if (o.type == Type::SELL)
        {
            if (p.holdings[o.name] >= o.amount)
            {
                p.holdings[o.name] -= o.amount;
                p.cash += o.amount * TodayPrices[o.name];
            }
            else
                continue;
        }
    }

    // Execute buy orders
    for (const order &o : orders)
    {
        if (o.type == Type::BUY)
        {
            if (p.cash >= o.amount * TodayPrices[o.name])
            {
                p.holdings[o.name] += o.amount;
                p.cash -= o.amount * TodayPrices[o.name];
            }
            else
                continue;
        }
    }
}
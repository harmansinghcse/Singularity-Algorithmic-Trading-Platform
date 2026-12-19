#include "Engine.hpp"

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
    // execute sell orders first
    for (order o : orders)
    {
        if (o.type == Type::SELL)
        {
            if (p.holdings[o.name] >= o.amount)
            {
                p.holdings[o.name] -= o.amount;
                p.cash += o.amount * TodayPrices[o.name];
            }
            else
                return;
        }
    }

    // execute buy orders
    for (order o : orders)
    {
        if (o.type == Type::BUY)
        {
            if (p.cash >= o.amount * TodayPrices[o.name])
            {
                p.holdings[o.name] += o.amount;
                p.cash -= o.amount * TodayPrices[o.name];
            }
            else
                return;
        }
    }
}
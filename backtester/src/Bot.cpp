#include "Bot.hpp"
#include <stdexcept>

Bot::Bot(std::string name, float initial_cash)
    : name(std::move(name)),
      portfolio(initial_cash)
{
}

void Bot::setStrategy(std::unique_ptr<Strategy> strategy)
{
    s = std::move(strategy);
}

void Bot::generate_orders(
    const std::unordered_map<std::string, std::span<const PriceRecord>> &market,
    const std::unordered_map<std::string, float> &todayPrices)
{
    if (!s)
        throw std::runtime_error("Bot " + name + " has no strategy assigned.");

    orders = s->makeDecision(market, todayPrices, portfolio);
}
Portfolio &Bot::give_portfolio()
{
    return portfolio;
}

std::vector<order> &Bot::give_orders()
{
    return orders;
}

std::string Bot::getStrategyName() const
{
    return s->getName();
}

std::string Bot::getName() const
{
    return name;
}
#include "Bot.hpp"

Bot::Bot(float initial_cash)
    : portfolio(initial_cash)
{
}

void Bot::generate_orders(
    const std::unordered_map<std::string, std::span<const PriceRecord>> &market,
    const std::unordered_map<std::string, float> &todayPrices)
{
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
#include "Bot.hpp"

Bot::Bot(float initial_cash)
    : portfolio(initial_cash)
{
}

std::vector<order> &Bot::give_orders()
{
    return orders;
}

Portfolio &Bot::give_portfolio()
{
    return portfolio;
}
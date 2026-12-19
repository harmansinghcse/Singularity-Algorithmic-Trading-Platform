#include "Bot.hpp"

std::vector<order> &Bot::give_orders()
{
    return orders;
}

Portfolio &Bot::give_portfolio()
{
    return portfolio;
}
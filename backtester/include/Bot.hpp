#pragma once
#include "Portfolio.hpp"
#include <vector>
#include "Strategy.hpp"

enum class Type
{
    BUY = 0,
    SELL = 1
};

struct order
{
    std::string name;
    int amount;
    Type type;
};

class Bot
{
public:
    Bot(float initial_cash);

    Portfolio portfolio;

    std::vector<order> orders;

    Strategy *s;

    std::vector<order> &give_orders();

    Portfolio &give_portfolio();
};
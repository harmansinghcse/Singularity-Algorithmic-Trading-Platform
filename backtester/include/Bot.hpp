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
private:
    Portfolio portfolio;

    std::vector<order> orders;

    Strategy *s;

public:
    std::vector<order> &give_orders();

    Portfolio &give_portfolio();
};
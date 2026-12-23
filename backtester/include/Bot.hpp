#pragma once

#include "Portfolio.hpp"
#include "Strategy.hpp"
#include "Order.hpp"

#include <vector>
#include <memory>

class Bot
{

private:
    std::string name;

public:
    Bot(std::string name, float initial_cash);

    Portfolio portfolio;

    std::vector<order> orders;

    std::unique_ptr<Strategy> s;

    void generate_orders(
        const std::unordered_map<std::string, std::span<const PriceRecord>> &market,
        const std::unordered_map<std::string, float> &todayPrices);

    std::vector<order> &give_orders();

    Portfolio &give_portfolio();

    std::string getStrategyName() const;

    void setStrategy(std::unique_ptr<Strategy> strategy);

    std::string getName() const;
};
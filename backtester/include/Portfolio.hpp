#pragma once

#include <unordered_map>
#include <string>
#include <iostream>
#include <vector>

struct PortfolioSnapshot
{
    float cash;
    std::unordered_map<std::string, int> holdings;
    float totalValue;
};

class Portfolio
{
private:
    float cash;

    std::unordered_map<std::string, int> holdings;

    std::vector<PortfolioSnapshot> history;

    friend class Engine;

public:
    Portfolio(float initial_cash);

    void setHistory(float totalValue);

    void display_portfolio();

    const std::unordered_map<std::string, int> &getHoldings() const;
};
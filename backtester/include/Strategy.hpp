#pragma once
#include "Market.hpp"
#include "Portfolio.hpp"

class Strategy
{
private:
public:
    virtual void makeDecision(
        const std::unordered_map<std::string, std::span<const PriceRecord>> &market,
        const std::unordered_map<std::string, float> &todayPrices,
        const Portfolio &portfolio) = 0;

    virtual ~Strategy() = default;
};

class justBuy : public Strategy
{
    void makeDecision(
        const std::unordered_map<std::string, std::span<const PriceRecord>> &market,
        const std::unordered_map<std::string, float> &todayPrices,
        const Portfolio &portfolio) override;
};
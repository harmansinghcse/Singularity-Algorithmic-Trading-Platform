#pragma once

#include "Market.hpp"
#include "Portfolio.hpp"
#include "Order.hpp"
#include "Indicators.hpp"

#include <unordered_map>
#include <span>
#include <vector>

class Strategy
{
public:
    virtual std::vector<order> makeDecision(
        const std::unordered_map<std::string, std::span<const PriceRecord>> &market,
        const std::unordered_map<std::string, float> &todayPrices,
        const Portfolio &portfolio) = 0;

    virtual std::string getName() const = 0;

    virtual ~Strategy() = default;
};

class SMAStrategy : public Strategy
{
public:
    std::vector<order> makeDecision(
        const std::unordered_map<std::string, std::span<const PriceRecord>> &market,
        const std::unordered_map<std::string, float> &todayPrices,
        const Portfolio &portfolio) override;

    std::string getName() const override;
};

class EMAStrategy : public Strategy
{
public:
    std::vector<order> makeDecision(
        const std::unordered_map<std::string, std::span<const PriceRecord>> &market,
        const std::unordered_map<std::string, float> &todayPrices,
        const Portfolio &portfolio) override;

    std::string getName() const override;
};

class RSIStrategy : public Strategy
{
public:
    std::vector<order> makeDecision(
        const std::unordered_map<std::string, std::span<const PriceRecord>> &market,
        const std::unordered_map<std::string, float> &todayPrices,
        const Portfolio &portfolio) override;

    std::string getName() const override;
};
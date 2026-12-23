#pragma once

#include "Bot.hpp"
#include "Market.hpp"

#include <unordered_map>
#include <string>
#include <vector>
#include <span>
#include <Portfolio.hpp>

class Engine
{
private:
    std::vector<Bot> bots;

    void execute(
        Portfolio &p,
        const std::vector<order> &orders,
        const std::unordered_map<std::string, float> &TodayPrices);

public:
    Engine() = default;

    void addBot(Bot b);

    void runBots(
        const Day day,
        const Date date,
        const std::unordered_map<std::string, std::span<const PriceRecord>> &MarketHistory,
        const std::unordered_map<std::string, float> &TodayPrices);

    void saveResults(
        const std::unordered_map<std::string, std::vector<PriceRecord>> &stocks,
        const std::vector<DayDate> &tradingDates,
        int simulationStartIndex);
};

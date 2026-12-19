#pragma once
#include "Bot.hpp"
#include "Market.hpp"

class Engine
{
private:
    std::vector<Bot> bots;

    std::unordered_map<std::string, std::span<const PriceRecord>> MarketHistory;
    std::unordered_map<std::string, float> TodayPrices;

public:
    // Engine constructor
    Engine(std::unordered_map<std::string, std::span<const PriceRecord>> &MarketHistory,
           std::unordered_map<std::string, float> &TodayPrices);

    // add new bots
    void addBot(const Bot &b);

    // make bots work on data
    void runBots();

    // get orders and portfolio and exectute accordingly
    void execute(Portfolio &p, const std::vector<order> &orders);
};
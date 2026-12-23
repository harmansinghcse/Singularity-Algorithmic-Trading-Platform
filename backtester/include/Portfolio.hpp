#pragma once

#include <chrono>
#include <string>
#include <unordered_map>
#include <vector>

using Date = std::chrono::year_month_day;
using Day = std::chrono::days;

enum class snapShotType
{
    PRE_TRADE = 0,
    POST_TRADE = 1
};

struct PortfolioSnapshot
{
    Day day;
    Date date;
    snapShotType type;
    float cash;
    std::unordered_map<std::string, int> holdings;
    float totalValue;

    PortfolioSnapshot(
        Day day,
        Date date,
        snapShotType type,
        float cash,
        std::unordered_map<std::string, int> holdings,
        float totalValue);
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

    void setHistory(Day day, Date date, snapShotType type);

    void display_portfolio();

    const std::unordered_map<std::string, int> &getHoldings() const;
};
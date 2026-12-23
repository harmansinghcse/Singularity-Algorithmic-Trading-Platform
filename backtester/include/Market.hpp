// initially assuming that the data set
// will have stock info corressponding to all the dates possible in five years.
// Excecption handling for dates and data will be introduced later.

// The market will load the data from the csv but will turn it to intermidate form based on days only.
// Date Format :- YEAR/MONTH/DAY

#pragma once

#include <unordered_map>
#include <vector>
#include <string>
#include <iostream>
#include <fstream>
#include <sstream>
#include <filesystem>
#include <chrono>
#include <span>
#include <memory>

using Date = std::chrono::year_month_day;
using Day = std::chrono::days;

class Engine;
class Bot;

struct DayDate
{
    Day day;
    Date date;

    DayDate(const std::string &startDate, const std::string &date);

    Date convertDate(const std::string &dateStr);

    void display();
};

struct PriceRecord
{
    double open;
    double high;
    double low;
    double close;
    long long volume;

    PriceRecord(std::string Open, std::string High,
                std::string Low, std::string Close,
                std::string Volume);

    void display() const;
};

class Market
{
private:
    size_t startIndex = 0;
    size_t todayIndex = 0;

    size_t simulationStartIndex = 0;

    std::vector<DayDate> tradingDates;

    std::unordered_map<std::string, std::vector<PriceRecord>> stocks;

    // Market owns the Engine
    std::unique_ptr<Engine> engine;

public:
    std::unordered_map<std::string, std::span<const PriceRecord>> MarketHistory;
    std::unordered_map<std::string, float> TodayPrices;

    Market(
        const std::string fileName,
        const std::string dateFile,
        std::string startDate,
        std::string today,
        std::string endDate);

    ~Market();

    // Bot management
    void addBot(Bot b);

    // Start simulation
    void startSimulation();

    // Parse stocks file
    void parseStockFile(
        const std::string fileName,
        const std::string start,
        const std::string endDate);

    // Load one stock
    void loadStock(
        const std::string fileName,
        const std::string start,
        const std::string endDate);

    // Load dates
    void loadDates(
        const std::string dateFile,
        const std::string startDate,
        const std::string today,
        const std::string endDate);

    // Set Market View
    void setMarketHistory();
    void setTodayPrices();

    // Display functions
    void display();
    void display_marketHistory();
    void display_todayPricses();

    // Advance simulation day
    void passDay();
};

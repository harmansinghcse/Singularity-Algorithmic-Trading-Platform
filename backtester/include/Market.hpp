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
using Date = std::chrono::year_month_day;
using Day = std::chrono::days;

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
    size_t startIndex;
    size_t todayIndex;

    std::vector<DayDate> tradingDates;

    std::unordered_map<std::string, std::vector<PriceRecord>> stocks;

public:
    std::unordered_map<std::string, std::span<const PriceRecord>> MarketHistory;
    std::unordered_map<std::string, float> TodayPrices;
    // constructor goes through index file of stocks and loads the individual stock using loadStock().
    Market(const std::string fileName, std::string startDate, std::string today, std::string endDate);

    // NOTE :- Assuming all the files will have all the same dates
    // load one stock info
    void loadStock(const std::string fileName, bool datesLoaded, const std::string start, const std::string today);

    // set Market View
    void setMarketHistory();
    void setTodayPrices();

    // display functions
    // show market;
    void display();
    // show MarketView
    void display_marketHistory();
    // display today prices;
    void display_todayPricses();
};
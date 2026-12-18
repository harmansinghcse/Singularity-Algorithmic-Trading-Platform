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

struct Date
{
    int Year;
    int Month;
    int Day;

    Date(std::string date);

    Date();

    void display() const;
};

class Market
{
private:
    Date startDate;

    Date today;

    std::vector<Date> tradingDates;

    std::unordered_map<std::string, std::vector<PriceRecord>> stocks;

public:
    // constructor goes through index file of stocks and loads the individual stock using loadStock().
    Market(const std::string fileName, std::string today, std::string startDate);

    // show market;
    void display();

    // NOTE :- Assuming all the files will have all the same dates
    // load one stock info
    void loadStock(const std::string fileName, bool datesLoaded);
};
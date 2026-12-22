#include "Market.hpp"

// Market Constructor
Market::Market(const std::string fileName, std::string startDate, std::string today, std::string endDate)
{
    bool datesLoaded = false;

    std::filesystem::path filePath =
        std::filesystem::path("data") / (fileName + ".csv");

    std::ifstream file(filePath);

    if (!file.is_open())
    {
        std::cerr << "Failed to open " << fileName << ".\n";
        return;
    }

    std::string line;

    while (std::getline(file, line))
    {
        this->loadStock(line, datesLoaded, startDate, today);
        datesLoaded = true;
    }
    this->startIndex = 0;
}

// loadStock()
void Market::loadStock(const std::string fileName, bool datesLoaded, const std::string start, const std::string today)
{
    std::filesystem::path filePath =
        std::filesystem::path("data") / (fileName + ".csv");

    std::ifstream file(filePath);

    if (!file.is_open())
    {
        std::cerr << "Failed to open " << fileName << ".\n";
        return;
    }

    std::string line;

    // Skip CSV header
    std::getline(file, line);

    while (std::getline(file, line))
    {
        std::stringstream ss(line);

        std::string date, open, high, low, close, volume;

        std::getline(ss, date, ',');
        std::getline(ss, open, ',');
        std::getline(ss, high, ',');
        std::getline(ss, low, ',');
        std::getline(ss, close, ',');
        std::getline(ss, volume, ',');

        if (!datesLoaded)
        {
            tradingDates.emplace_back(DayDate(start, date));
            if (date == today)
                this->todayIndex = tradingDates.size() - 1;
        }

        stocks[fileName].emplace_back(
            open, high, low, close, volume);
    }
}

// market display
void Market::display()
{

    std::cout << "Start Date :- ";
    this->tradingDates[startIndex].display();

    std::cout << "Today Date :- ";
    this->tradingDates[todayIndex].display();
    std::cout << "\n";

    std::cout << "Trading Dates :- \n";
    for (DayDate d : tradingDates)
    {
        d.display();
    }

    for (const auto &[name, stock] : stocks)
    {
        // Use size_t instead of int to match vector.size() and avoid compiler warnings
        for (size_t i = 0; i < stock.size(); i++)
        {
            std::cout << name << ":-  ";
            std::cout << " ";
            stock[i].display(); // Changed '->' to '.'
        }
        std::cout << "\n";
    }
}

// MarketView display
void Market::display_marketHistory()
{

    std::cout << "Start Date :- ";
    this->tradingDates[startIndex].display();

    std::cout << "Today Date :- ";
    this->tradingDates[todayIndex].display();
    std::cout << "\n";

    // std::cout << "Trading Dates :- \n";
    // for (DayDate d : tradingDates)
    // {
    //     d.display();
    // }

    for (const auto &[name, stock] : MarketHistory)
    {
        // Use size_t instead of int to match vector.size() and avoid compiler warnings
        for (size_t i = 0; i < stock.size(); i++)
        {
            std::cout << name << ":-  ";
            tradingDates.at(i).display();
            std::cout << " ";
            stock[i].display();
        }
        std::cout << "\n";
    }
}

// display today prices
void Market::display_todayPricses()
{
    for (const auto &[name, price] : TodayPrices)
    {
        std::cout << name << " :- " << price << " \n";
    }
}

// set MarketView
void Market::setMarketHistory()
{
    for (const auto &[name, stock] : stocks)
    {
        MarketHistory[name] = std::span<const PriceRecord>(
            stock.data() + startIndex,
            todayIndex - startIndex);
    }
}

// set today prices
void Market::setTodayPrices()
{
    for (const auto &[name, stock] : stocks)
    {
        TodayPrices[name] = stock.at(todayIndex).open;
    }
}
#include "Market.hpp"

// Market Constructor
Market::Market(const std::string fileName, std::string today, std::string startDate)
{

    bool datesLoaded = false;

    this->today = Date(today);
    this->startDate = Date(startDate);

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
        this->loadStock(line, datesLoaded);
        datesLoaded = true;
    }
}

// loadStock()
void Market::loadStock(const std::string fileName, bool datesLoaded)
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
            tradingDates.emplace_back(date);

        stocks[fileName].emplace_back(
            open, high, low, close, volume);
    }
}

// market display
void Market::display()
{

    std::cout << "Start Date :- ";
    this->startDate.display();

    std::cout << "Today Date :- ";
    this->today.display();
    std::cout << "\n";

    // std::cout << "Trading Dates :- \n";
    // for (Date d : tradingDates)
    // {
    //     d.display();
    // }

    for (const auto &[name, stock] : stocks)
    {
        // Use size_t instead of int to match vector.size() and avoid compiler warnings
        for (size_t i = 0; i < stock.size(); i++)
        {
            std::cout << name << ":-  ";
            tradingDates[i].display();
            std::cout << " ";
            stock[i].display(); // Changed '->' to '.'
        }
        std::cout << "\n";
    }
}
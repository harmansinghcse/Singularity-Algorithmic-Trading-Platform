#include "Market.hpp"
#include "Engine.hpp"
#include "Bot.hpp"

#include <memory>
#include <utility>

// Market Constructor
Market::Market(
    const std::string fileName,
    const std::string dateFile,
    std::string startDate,
    std::string today,
    std::string endDate)
{
    loadDates(dateFile, startDate, today, endDate);

    parseStockFile(fileName, startDate, endDate);

    // Market owns Engine
    engine = std::make_unique<Engine>();
}

// Destructor
Market::~Market() = default;

// Add Bot
void Market::addBot(Bot b)
{
    engine->addBot(std::move(b));
}

// Start Simulation
void Market::startSimulation()
{
    if (tradingDates.empty())
    {
        std::cerr << "No trading dates loaded.\n";
        return;
    }

    while (true)
    {
        std::cout << "\n================================\n";
        std::cout << "SIMULATION DAY: ";
        tradingDates.at(todayIndex).display();
        std::cout << "================================\n";

        std::cout << "Setting market history...\n";
        setMarketHistory();

        std::cout << "Setting today's prices...\n";
        setTodayPrices();

        std::cout << "Running bots...\n";

        engine->runBots(
            tradingDates[todayIndex].day,
            tradingDates[todayIndex].date,
            MarketHistory,
            TodayPrices);

        std::cout << "Bots completed successfully.\n";

        if (todayIndex + 1 >= tradingDates.size())
            break;

        passDay();
    }

    std::cout << "\nSimulation completed.\n";

    engine->saveResults(stocks, tradingDates, simulationStartIndex);

    std::cout << "Portfolio results exported.\n";
}
// Parse stocks file
void Market::parseStockFile(
    const std::string fileName,
    const std::string start,
    const std::string endDate)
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

    while (std::getline(file, line))
    {
        loadStock(line, start, endDate);
    }
}

// Load one stock
void Market::loadStock(
    const std::string fileName,
    const std::string startDate,
    const std::string endDate)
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

    bool startFound = false;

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

        if (!startFound)
        {
            if (date != startDate)
                continue;

            startFound = true;
        }

        stocks[fileName].emplace_back(
            open, high, low, close, volume);

        if (date == endDate)
            break;
    }
}

// Load trading dates
void Market::loadDates(
    const std::string dateFile,
    std::string startDate,
    std::string today,
    std::string endDate)
{
    std::filesystem::path filePath =
        std::filesystem::path("data") / (dateFile + ".csv");

    std::ifstream file(filePath);

    if (!file.is_open())
    {
        std::cerr << "Failed to open " << dateFile << ".\n";
        return;
    }

    std::string line;
    bool startFound = false;

    // Skip header
    std::getline(file, line);

    while (std::getline(file, line))
    {
        if (!startFound)
        {
            if (line != startDate)
                continue;

            startFound = true;
            startIndex = 0;
        }

        tradingDates.emplace_back(DayDate(startDate, line));

        if (line == today)
        {
            todayIndex = tradingDates.size() - 1;
            simulationStartIndex = todayIndex;
        }

        if (line == endDate)
            break;
    }
}

// Set Market History
void Market::setMarketHistory()
{
    for (const auto &[name, stock] : stocks)
    {
        MarketHistory[name] = std::span<const PriceRecord>(
            stock.data(),
            todayIndex + 1);
    }
}

// Set Today's Prices
void Market::setTodayPrices()
{
    for (const auto &[name, stock] : stocks)
    {
        TodayPrices[name] = stock.at(todayIndex).open;
    }
}

// Display complete market
void Market::display()
{
    for (const auto &[name, stock] : stocks)
    {
        std::cout << name << " :- \n";

        for (size_t i = 0; i < stock.size(); i++)
        {
            tradingDates.at(i).display();
            stock.at(i).display();
        }
    }
}

// Display Market History
void Market::display_marketHistory()
{
    for (const auto &[name, stock] : stocks)
    {
        std::cout << "start\n";
        tradingDates.at(startIndex).display();

        std::cout << "end\n";
        tradingDates.at(todayIndex).display();

        std::cout << name << " :- \n";

        for (size_t i = startIndex; i <= todayIndex; i++)
        {
            tradingDates.at(i).display();
            stock.at(i).display();
        }
    }
}

// Display Today's Prices
void Market::display_todayPricses()
{
    for (const auto &[name, price] : TodayPrices)
    {
        std::cout << name << " :- " << price << "\n";
    }
}

// Advance simulation day
void Market::passDay()
{
    if (todayIndex + 1 < tradingDates.size())
        todayIndex++;
}

#include "Engine.hpp"

#include <utility>
#include <fstream>
#include <filesystem>
#include <iomanip>
#include <sstream>
#include <stdexcept>

// Add bot
void Engine::addBot(Bot b)
{
    bots.push_back(std::move(b));
}

// Generate and execute orders
void Engine::runBots(
    const Day day,
    const Date date,
    const std::unordered_map<std::string, std::span<const PriceRecord>> &MarketHistory,
    const std::unordered_map<std::string, float> &TodayPrices)
{

    // Phase 1: Snapshot all portfolios
    for (Bot &b : bots)
        b.portfolio.setHistory(day, date, snapShotType::PRE_TRADE);

    // Phase 2: Generate all orders
    for (Bot &b : bots)
        b.generate_orders(MarketHistory, TodayPrices);

    // Phase 3: Execute orders for every bot
    for (Bot &b : bots)
    {
        execute(b.give_portfolio(), b.give_orders(), TodayPrices);
        b.portfolio.setHistory(day, date, snapShotType::POST_TRADE);
    }
}

// Execute orders
void Engine::execute(
    Portfolio &p,
    const std::vector<order> &orders,
    const std::unordered_map<std::string, float> &TodayPrices)
{
    constexpr float FEE_RATE = 0.001f; // 0.1%

    // Phase 1: Execute SELL orders
    for (const order &o : orders)
    {
        if (o.type != Type::SELL || o.amount <= 0)
            continue;

        auto price = TodayPrices.find(o.name);
        auto holding = p.holdings.find(o.name);

        if (price == TodayPrices.end() ||
            holding == p.holdings.end() ||
            price->second <= 0)
            continue;

        if (holding->second >= o.amount)
        {
            float tradeValue = o.amount * price->second;
            float fee = tradeValue * FEE_RATE;

            holding->second -= o.amount;
            p.cash += tradeValue - fee;

            if (holding->second == 0)
                p.holdings.erase(holding);
        }
    }

    // Phase 2: Execute BUY orders
    for (const order &o : orders)
    {
        if (o.type != Type::BUY || o.amount <= 0)
            continue;

        auto price = TodayPrices.find(o.name);

        if (price == TodayPrices.end() || price->second <= 0)
            continue;

        float tradeValue = o.amount * price->second;
        float fee = tradeValue * FEE_RATE;
        float totalCost = tradeValue + fee;

        if (p.cash >= totalCost)
        {
            p.holdings[o.name] += o.amount;
            p.cash -= totalCost;
        }
    }
}

// save results
void Engine::saveResults(
    const std::unordered_map<std::string, std::vector<PriceRecord>> &stocks,
    const std::vector<DayDate> &tradingDates,
    int simulationStartIndex)
{
    std::filesystem::path resultsPath = "../../backtester/results";
    std::filesystem::create_directories(resultsPath);

    int botNumber = 1;

    for (Bot &b : bots)
    {
        std::string folder = (resultsPath / ("Bot_" + std::to_string(botNumber))).string();

        std::filesystem::create_directories(folder);

        // ==================================
        // 1. Save bot metadata
        // ==================================

        std::ofstream metadata(folder + "/metadata.json");

        if (!metadata.is_open())
            throw std::runtime_error("Could not create metadata.json");

        metadata << "{\n"
                 << "  \"bot_id\": " << botNumber << ",\n"
                 << "  \"bot_name\": \"" << b.getName() << "\",\n"
                 << "  \"strategy\": \"" << b.getStrategyName() << "\"\n"
                 << "}\n";

        metadata.close();

        // ==================================
        // 2. Create portfolio CSV
        // ==================================

        std::ofstream file(folder + "/portfolio.csv");

        if (!file.is_open())
            throw std::runtime_error("Could not create portfolio.csv");

        file << "Date,Snapshot,Cash,TotalValue,Holdings\n";

        // ==================================
        // 3. Calculate and save snapshots
        // ==================================

        for (PortfolioSnapshot &snapshot : b.portfolio.history)
        {
            size_t index = simulationStartIndex;
            ;

            while (index < tradingDates.size() &&
                   tradingDates[index].date != snapshot.date)
            {
                index++;
            }

            if (index == tradingDates.size())
                throw std::runtime_error("Snapshot date not found.");

            double totalValue = snapshot.cash;

            for (const auto &[symbol, quantity] : snapshot.holdings)
            {
                auto stock = stocks.find(symbol);

                if (stock == stocks.end() ||
                    index >= stock->second.size())
                {
                    throw std::runtime_error(
                        "Missing stock data: " + symbol);
                }

                const PriceRecord &price = stock->second[index];

                double currentPrice =
                    (snapshot.type == snapShotType::PRE_TRADE)
                        ? price.open
                        : price.close;

                totalValue += quantity * currentPrice;
            }

            snapshot.totalValue = static_cast<float>(totalValue);

            // Format date
            std::ostringstream dateStream;

            dateStream << static_cast<int>(snapshot.date.year()) << "-"
                       << std::setfill('0') << std::setw(2)
                       << static_cast<unsigned>(snapshot.date.month()) << "-"
                       << std::setw(2)
                       << static_cast<unsigned>(snapshot.date.day());

            // Write CSV row
            file << dateStream.str() << ","
                 << (snapshot.type == snapShotType::PRE_TRADE
                         ? "PRE_TRADE"
                         : "POST_TRADE")
                 << ","
                 << snapshot.cash << ","
                 << snapshot.totalValue << ",\"";

            bool first = true;

            for (const auto &[symbol, quantity] : snapshot.holdings)
            {
                if (!first)
                    file << ";";

                file << symbol << ":" << quantity;
                first = false;
            }

            file << "\"\n";
        }

        file.close();

        botNumber++;
    }

    std::cout << "\nResults successfully exported.\n";
}
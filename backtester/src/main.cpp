#include "Market.hpp"
#include "Engine.hpp"
#include "Bot.hpp"
#include "Portfolio.hpp"
#include "Strategy.hpp"

#include <iostream>
#include <memory>
#include <exception>
#include <utility>

int main()
{
    try
    {
        // Load market data
        Market market(
            "Stock",
            "date",
            "2020-01-01",
            "2020-06-01",
            "2020-12-31");

        // Create bot
        Bot bot1("Bot_1", 100000.0f);
        Bot bot2("Bot_2", 300000.0f);

        // Attach strategy
        bot1.setStrategy(std::make_unique<SMAStrategy>());
        bot2.setStrategy(std::make_unique<EMAStrategy>());

        // Add bot to market
        market.addBot(std::move(bot1));
        market.addBot(std::move(bot2));

        // Run simulation and export results
        market.startSimulation();

        std::cout << "\nProgram completed successfully.\n";
    }
    catch (const std::exception &e)
    {
        std::cerr << "Error: " << e.what() << '\n';
        return 1;
    }

    return 0;
}
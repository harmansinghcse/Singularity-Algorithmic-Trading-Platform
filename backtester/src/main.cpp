#include "Market.hpp"
#include "Portfolio.hpp"
#include "Engine.hpp"
#include "Bot.hpp"

int main()
{

    Market market("Stock", "2022-12-16", "2023-12-14", "2024-12-31");
    market.display();
    // market.setMarketHistory();
    // std::cout << "\n\nMarket View";
    // market.setTodayPrices();
    // market.display_marketHistory();

    // Engine engine(market.MarketHistory, market.TodayPrices);

    // // Create a portfolio with initial cash
    // Bot b(10000.0f);

    // // Create dummy orders
    // std::vector<order>
    //     orders;

    // orders.push_back({"RELIANCE", 10, Type::BUY});
    // orders.push_back({"MRF", 5, Type::BUY});
    // orders.push_back({"MRF", 3, Type::SELL});

    // b.orders = orders;

    // // Create engine

    // // Test execution
    // b.portfolio.display_portfolio();
    // engine.execute(b.give_portfolio(), b.give_orders());
    // b.portfolio.display_portfolio();

    return 0;
}
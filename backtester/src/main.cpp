#include "Market.hpp"

int main()
{

    Market market("Stock", "2026-12-16", "2026-12-14");
    market.display();
    market.setMarketHistory();
    std::cout << "\n\nMarket View";
    market.setTodayPrices();
    market.display_marketHistory();

    return 0;
}
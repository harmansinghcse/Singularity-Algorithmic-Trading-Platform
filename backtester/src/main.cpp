#include "Market.hpp"
#include "Bot.hpp"
#include "Strategy.hpp"

#include <memory>
#include <utility>

int main()
{
    Market market(
        "Stock",
        "date",
        "2020-01-01",
        "2020-06-01",
        "2020-12-31");

    Bot b1(10000.0f);
    b1.s = std::make_unique<SMAStrategy>();

    Bot b2(10000.0f);
    b2.s = std::make_unique<RSIStrategy>();

    market.addBot(std::move(b1));
    market.addBot(std::move(b2));

    market.startSimulation();

    return 0;
}
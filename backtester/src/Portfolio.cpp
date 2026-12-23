#include "Portfolio.hpp"

Portfolio::Portfolio(float initial_cash) : cash(initial_cash) {}

void Portfolio::display_portfolio()
{
    std::cout << "Cash :- " << cash << "\n";
    for (const auto &[name, amount] : holdings)
    {
        std::cout << name << " :- " << amount << "\n";
    }
}

void Portfolio::setHistory(float totalValue)
{
    history.push_back({cash,
                       holdings,
                       totalValue});
}

const std::unordered_map<std::string, int> &Portfolio::getHoldings() const
{
    return holdings;
}
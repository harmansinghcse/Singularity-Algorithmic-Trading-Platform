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
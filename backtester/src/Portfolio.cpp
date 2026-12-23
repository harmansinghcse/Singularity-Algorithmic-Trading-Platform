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

void Portfolio::setHistory(Day day, Date date, snapShotType type)
{
    history.emplace_back(PortfolioSnapshot(day, date, type, cash, holdings))
}

const std::unordered_map<std::string, int> &Portfolio::getHoldings() const
{
    return holdings;
}

PortfolioSnapshot::PortfolioSnapshot(
    Day day,
    Date date,
    snapShotType type,
    float cash,
    std::unordered_map<std::string, int> holdings)
    : day(day),
      date(date),
      type(type),
      cash(cash),
      holdings(std::move(holdings))
{
}
#pragma once
#include <unordered_map>
#include <string>
class Portfolio
{
private:
    float cash;

    std::unordered_map<std::string, int> holdings;

    Portfolio(float initial_cash);
    friend class Engine;
};
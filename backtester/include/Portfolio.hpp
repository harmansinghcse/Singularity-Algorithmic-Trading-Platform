#pragma once
#include <unordered_map>
#include <string>
#include <iostream>

class Portfolio
{
private:
    float cash;

    std::unordered_map<std::string, int> holdings;
    friend class Engine;

public:
    Portfolio(float initial_cash);

    void display_portfolio();
};
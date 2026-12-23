#pragma once

#include <string>

enum class Type
{
    BUY = 0,
    SELL = 1
};

struct order
{
    std::string name;
    int amount;
    Type type;
};
#pragma once
#include <iostream>

// type of the Order
enum class TransactionType
{
    MARKET,
    LIMIT
};

// Buy or Sell
enum class OrderType
{
    BUY,
    SELL
};

// Reference of Order to keep in the unordered_map
struct OrderReference
{
    float price;
    int Id;

    OrderReference(float price, int Id);
};

// Structure of the orders received
struct Order
{
    std::string shareSymbol;
    int amount;
    float price;
    int orderId;
    OrderType orderType;
    TransactionType transactionType;

    Order(std::string shareSymbol,
          int amount,
          float price,
          int orderId,
          OrderType ordertype,
          TransactionType transactionType);
};

// trade strcuture
struct Trade
{
    int BuyerId;
    int SellerId;

    float price;
    int amount;

    std::string symbol;

    Trade(int BuyerId, int SellerId, int amount, float price, std::string symbol);
};

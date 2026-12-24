#pragma once
#include <list>
#include <iostream>
#include <unordered_map>
#include "OrderUtility.hpp"

// OrderBook class
class OrderBook
{
private:
    std::list<Order> orders;
    std::list<Trade> trades;

    std::unordered_map<std::string, OrderReference> BestBuy;
    std::unordered_map<std::string, OrderReference> BestSell;

    std::unordered_map<int, std::list<Order>::iterator> OrderIdIndex;

public:
    OrderBook() = default;

    void addOrder(Order);

    void addRestOrder(Order);

    void updateBestBuy(const std::string &symbol);
    void updateBestSell(const std::string &symbol);

    void updateIdIndex(int, std::list<Order>::iterator);

    // void cancelOrder(int);

    void createTrade(Trade trade);

    void cancelOrder(int Id);

    // find compateible orders
    Order *findCompatible(Order order);

    void execute(Order &resting, Order &incoming);

    // display orders
    void displayTrades() const;
};

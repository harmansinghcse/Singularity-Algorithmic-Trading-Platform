
#include "OrderBook.hpp"
#include <iostream>

int main()
{
    OrderBook book;

    std::cout << "========== ADDING BUY ORDERS ==========\n";

    // RELIANCE
    book.addOrder(Order("RELIANCE", 10, 100.0f, 1,
                        OrderType::BUY, TransactionType::LIMIT));

    book.addOrder(Order("RELIANCE", 15, 95.0f, 2,
                        OrderType::BUY, TransactionType::LIMIT));

    // TCS
    book.addOrder(Order("TCS", 20, 3500.0f, 3,
                        OrderType::BUY, TransactionType::LIMIT));

    std::cout << "\n========== ADDING SELL ORDERS ==========\n";

    // Partial fill of RELIANCE BUY 1
    book.addOrder(Order("RELIANCE", 4, 90.0f, 4,
                        OrderType::SELL, TransactionType::LIMIT));

    // Complete remaining RELIANCE BUY 1 and partially fill BUY 2
    book.addOrder(Order("RELIANCE", 12, 90.0f, 5,
                        OrderType::SELL, TransactionType::LIMIT));

    // Partial fill of TCS BUY
    book.addOrder(Order("TCS", 5, 3400.0f, 6,
                        OrderType::SELL, TransactionType::LIMIT));

    // Leave unmatched SELL orders
    book.addOrder(Order("INFY", 10, 1800.0f, 7,
                        OrderType::SELL, TransactionType::LIMIT));

    book.addOrder(Order("INFY", 15, 1850.0f, 8,
                        OrderType::SELL, TransactionType::LIMIT));

    std::cout << "\n========== ADDING MORE BUY ORDERS ==========\n";

    // Partially fill the best INFY SELL
    book.addOrder(Order("INFY", 4, 1900.0f, 9,
                        OrderType::BUY, TransactionType::LIMIT));

    // Leave unmatched BUY order
    book.addOrder(Order("WIPRO", 20, 500.0f, 10,
                        OrderType::BUY, TransactionType::LIMIT));

    std::cout << "\n========== FINAL EXECUTED TRADES ==========\n";
    book.displayTrades();

    return 0;
}

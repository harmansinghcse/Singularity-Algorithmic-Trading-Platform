
#include "OrderBook.hpp"
#include <iostream>

int main()
{
    OrderBook book;

    // ==========================================
    // TEST 1: ADD LIMIT BUY ORDERS
    // ==========================================

    std::cout << "\n========== TEST 1: LIMIT BUY ==========\n";

    book.addOrder(Order("RELIANCE", 10, 100.0f, 1,
                        OrderType::BUY, TransactionType::LIMIT));

    book.addOrder(Order("RELIANCE", 10, 95.0f, 2,
                        OrderType::BUY, TransactionType::LIMIT));

    // ==========================================
    // TEST 2: ADD LIMIT SELL ORDERS
    // ==========================================

    std::cout << "\n========== TEST 2: LIMIT SELL ==========\n";

    book.addOrder(Order("RELIANCE", 5, 90.0f, 3,
                        OrderType::SELL, TransactionType::LIMIT));

    // Should partially fill BUY order 1.
    // Remaining BUY order 1: 5 shares.

    // ==========================================
    // TEST 3: MARKET BUY
    // ==========================================

    std::cout << "\n========== TEST 3: MARKET BUY ==========\n";

    // No resting SELL orders exist for TCS.
    // This MARKET order should not enter the book.
    book.addOrder(Order("TCS", 10, 0.0f, 4,
                        OrderType::BUY, TransactionType::MARKET));

    // ==========================================
    // TEST 4: ADD SELL LIQUIDITY
    // ==========================================

    std::cout << "\n========== TEST 4: ADD SELL LIQUIDITY ==========\n";

    book.addOrder(Order("TCS", 5, 200.0f, 5,
                        OrderType::SELL, TransactionType::LIMIT));

    book.addOrder(Order("TCS", 10, 205.0f, 6,
                        OrderType::SELL, TransactionType::LIMIT));

    // ==========================================
    // TEST 5: MARKET BUY WITH MULTIPLE FILLS
    // ==========================================

    std::cout << "\n========== TEST 5: MARKET BUY ==========\n";

    // Consumes 5 @ 200 and 7 @ 205.
    book.addOrder(Order("TCS", 12, 0.0f, 7,
                        OrderType::BUY, TransactionType::MARKET));

    // ==========================================
    // TEST 6: MARKET SELL
    // ==========================================

    std::cout << "\n========== TEST 6: MARKET SELL ==========\n";

    book.addOrder(Order("INFY", 10, 1800.0f, 8,
                        OrderType::BUY, TransactionType::LIMIT));

    book.addOrder(Order("INFY", 10, 1790.0f, 9,
                        OrderType::BUY, TransactionType::LIMIT));

    // Consumes 10 @ 1800 and 5 @ 1790.
    book.addOrder(Order("INFY", 15, 0.0f, 10,
                        OrderType::SELL, TransactionType::MARKET));

    // ==========================================
    // TEST 7: CANCEL BEST BUY
    // ==========================================

    std::cout << "\n========== TEST 7: CANCEL ORDER ==========\n";

    book.addOrder(Order("WIPRO", 10, 500.0f, 11,
                        OrderType::BUY, TransactionType::LIMIT));

    book.addOrder(Order("WIPRO", 10, 490.0f, 12,
                        OrderType::BUY, TransactionType::LIMIT));

    book.cancelOrder(11);

    // ==========================================
    // TEST 8: CANCEL UNKNOWN ORDER
    // ==========================================

    std::cout << "\n========== TEST 8: INVALID CANCEL ==========\n";

    book.cancelOrder(999);

    // ==========================================
    // TEST 9: CANCEL ALREADY CANCELLED ORDER
    // ==========================================

    std::cout << "\n========== TEST 9: REPEATED CANCEL ==========\n";

    book.cancelOrder(11);

    // ==========================================
    // TEST 10: MARKET SELL WITH INSUFFICIENT LIQUIDITY
    // ==========================================

    std::cout << "\n========== TEST 10: PARTIAL MARKET SELL ==========\n";

    book.addOrder(Order("HDFC", 4, 1600.0f, 13,
                        OrderType::BUY, TransactionType::LIMIT));

    // Only 4 shares execute. Remaining 6 should be discarded.
    book.addOrder(Order("HDFC", 10, 0.0f, 14,
                        OrderType::SELL, TransactionType::MARKET));

    // ==========================================
    // FINAL TRADE HISTORY
    // ==========================================

    std::cout << "\n========== FINAL TRADE HISTORY ==========\n";

    book.displayTrades();

    return 0;
}

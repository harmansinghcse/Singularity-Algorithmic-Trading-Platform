#include "OrderUtility.hpp"

Order::Order(std::string shareSymbol,
             int amount,
             float price,
             int orderId,
             OrderType orderType,
             TransactionType transactionType)
    : shareSymbol(shareSymbol),
      amount(amount),
      price(price),
      orderId(orderId),
      orderType(orderType),
      transactionType(transactionType)
{
}
OrderReference::OrderReference(float price, int Id) : price(price), Id(Id)
{
}

Trade::Trade(int BuyerId,
             int SellerId,
             int amount,
             float price,
             std::string symbol)
    : BuyerId(BuyerId),
      SellerId(SellerId),
      amount(amount),
      price(price),
      symbol(symbol)
{
}
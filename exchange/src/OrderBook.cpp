#include "OrderBook.hpp"
#include <limits>

void OrderBook::addOrder(Order order)
{
    while (order.amount > 0)
    {
        Order *resting = findCompatible(order);

        if (resting == nullptr)
        {
            if (order.transactionType == TransactionType::LIMIT)
                addRestOrder(order);

            // MARKET order: discard remaining quantity.
            return;
        }

        execute(*resting, order);
    }
}

// add the rest order to the orders
void OrderBook::addRestOrder(Order order)
{
    auto it = orders.insert(orders.end(), order);
    updateIdIndex(order.orderId, it);

    if (order.orderType == OrderType::BUY)
        updateBestBuy(order.shareSymbol);
    else
        updateBestSell(order.shareSymbol);
}

// update the order Id index
void OrderBook::updateIdIndex(int Id, std::list<Order>::iterator iterator)
{
    OrderIdIndex[Id] = iterator;
}

// update bestBuy for all shares present in the map
void OrderBook::updateBestBuy(const std::string &symbol)
{
    float max = std::numeric_limits<float>::lowest();
    int id = -1;
    for (const Order &order : orders)
    {
        if (order.shareSymbol == symbol && order.orderType == OrderType::BUY)
        {
            if (order.price > max)
            {
                id = order.orderId;
                max = order.price;
            }
        }
    }

    if (id == -1)
        BestBuy.erase(symbol);
    else
        BestBuy.insert_or_assign(symbol, OrderReference(max, id));
}

// update bestBuy for all shares present in the map
void OrderBook::updateBestSell(const std::string &symbol)
{

    float min = std::numeric_limits<float>::max();
    int id = -1;
    for (const Order &order : orders)
    {
        if (order.shareSymbol == symbol && order.orderType == OrderType::SELL)
        {
            if (order.price < min)
            {
                id = order.orderId;
                min = order.price;
            }
        }
    }

    if (id == -1)
        BestSell.erase(symbol);
    else
        BestSell.insert_or_assign(symbol, OrderReference(min, id));
}

Order *OrderBook::findCompatible(Order order)
{
    if (order.orderType == OrderType::SELL)
    {
        auto best = BestBuy.find(order.shareSymbol);

        if (best == BestBuy.end())
            return nullptr;

        if (order.transactionType == TransactionType::LIMIT &&
            best->second.price < order.price)
            return nullptr;

        auto it = OrderIdIndex.find(best->second.Id);

        if (it == OrderIdIndex.end())
            return nullptr;

        return &(*it->second);
    }
    else
    {
        auto best = BestSell.find(order.shareSymbol);

        if (best == BestSell.end())
            return nullptr;

        if (order.transactionType == TransactionType::LIMIT &&
            best->second.price > order.price)
            return nullptr;

        auto it = OrderIdIndex.find(best->second.Id);

        if (it == OrderIdIndex.end())
            return nullptr;

        return &(*it->second);
    }
}

// execute orders
void OrderBook::execute(Order &resting, Order &incoming)
{
    if (resting.orderType == OrderType::BUY)
    {
        if (resting.amount >= incoming.amount)
        {
            createTrade(Trade(resting.orderId, incoming.orderId, incoming.amount, resting.price, resting.shareSymbol));
            resting.amount -= incoming.amount;
            incoming.amount = 0;
            if (resting.amount == 0)
            {
                std::string symbol = resting.shareSymbol;
                int id = resting.orderId;

                auto it = OrderIdIndex.find(id);
                orders.erase(it->second);
                OrderIdIndex.erase(it);

                updateBestBuy(symbol);
            }
        }
        else
        {
            std::string symbol = incoming.shareSymbol;

            createTrade(Trade(resting.orderId, incoming.orderId, resting.amount, resting.price, resting.shareSymbol));
            incoming.amount -= resting.amount;
            resting.amount = 0;
            orders.erase(OrderIdIndex[resting.orderId]);
            OrderIdIndex.erase(resting.orderId);
            updateBestBuy(symbol);

            if (!BestBuy.contains(symbol))
                return;
        }
    }
    else
    {
        if (resting.amount >= incoming.amount)
        {
            createTrade(Trade(incoming.orderId, resting.orderId, incoming.amount, resting.price, resting.shareSymbol));
            resting.amount -= incoming.amount;
            incoming.amount = 0;
            if (resting.amount == 0)
            {
                std::string symbol = resting.shareSymbol;
                int id = resting.orderId;

                auto it = OrderIdIndex.find(id);
                orders.erase(it->second);
                OrderIdIndex.erase(it);

                updateBestSell(symbol);
            }
        }
        else
        {
            std::string symbol = incoming.shareSymbol;

            createTrade(Trade(incoming.orderId, resting.orderId, resting.amount, resting.price, resting.shareSymbol));
            incoming.amount -= resting.amount;
            resting.amount = 0;
            orders.erase(OrderIdIndex[resting.orderId]);
            OrderIdIndex.erase(resting.orderId);
            updateBestSell(symbol);

            if (!BestSell.contains(symbol))
                return;
        }
    }
}

// trades
void OrderBook::createTrade(Trade trade)
{
    trades.push_back(trade);
}

void OrderBook::displayTrades() const
{
    std::cout << "\n========== EXECUTED TRADES ==========\n";

    for (const Trade &trade : trades)
    {
        std::cout
            << "Symbol: " << trade.symbol
            << " | Buyer: " << trade.BuyerId
            << " | Seller: " << trade.SellerId
            << " | Amount: " << trade.amount
            << " | Price: " << trade.price
            << '\n';
    }

    std::cout << "=====================================\n";
}

// cancel the orders
void OrderBook::cancelOrder(int orderId)
{
    auto it = OrderIdIndex.find(orderId);

    // Order doesn't exist
    if (it == OrderIdIndex.end())
    {
        std::cout << "CANCEL FAILED: Order ID "
                  << orderId << " not found.\n";
        return;
    }

    auto orderIt = it->second;

    std::string symbol = orderIt->shareSymbol;
    OrderType type = orderIt->orderType;

    // Remove from main storage
    orders.erase(orderIt);

    // Remove from ID index
    OrderIdIndex.erase(it);

    // Update best price
    if (type == OrderType::BUY)
        updateBestBuy(symbol);
    else
        updateBestSell(symbol);

    std::cout << "ORDER CANCELLED: " << orderId << '\n';
}

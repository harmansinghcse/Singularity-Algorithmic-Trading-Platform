# Order Book Design

**Owner:** Harman | **Validator:** Mehar

## 1. Inputs

The order book receives an `Order` object containing:

| Field             | Description                  |
| ----------------- | ---------------------------- |
| `shareSymbol`     | Stock symbol (e.g. RELIANCE) |
| `amount`          | Number of shares             |
| `price`           | Limit price                  |
| `orderId`         | Unique order identifier      |
| `orderType`       | BUY or SELL                  |
| `transactionType` | MARKET or LIMIT              |

Each incoming order is passed to `addOrder()`.

The order book attempts to match it against existing orders. Any unfilled quantity is added to the resting orders.

## 2. How the Book Is Stored

The order book uses a combination of linked lists and hash maps.

### Main storage

- `std::list<Order> orders` – Stores all currently resting orders.
- `std::list<Trade> trades` – Stores executed trades.

### Lookup structures

- `BestBuy` – Maps each stock symbol to its highest-priced resting BUY order.
- `BestSell` – Maps each stock symbol to its lowest-priced resting SELL order.
- `OrderIdIndex` – Maps each order ID to its iterator in the `orders` list.

The `OrderReference` structure stores:

- `price`
- `Id`

### Architecture

```text
                    ORDER BOOK
                         |
          +--------------+--------------+
          |              |              |
        orders          trades       Lookup Maps
          |              |              |
      list<Order>    list<Trade>    +----+-------------+
                                    |    |              |
                                BestBuy BestSell OrderIdIndex
```

### Finding the best price

- BUY: Highest price.
- SELL: Lowest price.

The best-price maps provide direct average O(1) lookup by symbol.

When the best order is removed or its quantity becomes zero, the corresponding best-price entry is recalculated by scanning the remaining orders for that symbol.

### Finding an order by ID

`OrderIdIndex` provides average O(1) lookup.

It stores the iterator of each order in the linked list, allowing direct access without searching the entire list.

This also makes order cancellation efficient.

## 3. Why This Structure?

Several data structures were considered.

| Structure       | Advantages                                         | Disadvantages                                          |
| --------------- | -------------------------------------------------- | ------------------------------------------------------ |
| `vector<Order>` | Cache-friendly, simple                             | Erasing invalidates iterators; removal shifts elements |
| `list<Order>`   | Stable iterators, efficient insertion and deletion | Poor cache locality, no random access                  |
| `unordered_map` | Average O(1) lookup                                | Does not maintain price priority                       |

### Why use a combination?

A linked list provides stable iterators, allowing `OrderIdIndex` to reference orders even when other orders are inserted or erased.

Hash maps provide fast access to:

- Best BUY order by symbol.
- Best SELL order by symbol.
- Any order by ID.

## 4. Matching Rules

### When does an incoming order trade?

An incoming order can match only against an opposite-side order for the same stock symbol.

For LIMIT orders:

- Incoming BUY matches if its limit price is greater than or equal to the best SELL price.
- Incoming SELL matches if its limit price is less than or equal to the best BUY price.

### Price priority

- BUY orders: Highest price gets priority.
- SELL orders: Lowest price gets priority.

At the same price, the earliest resting order gets priority (FIFO).

### Execution price

The execution price is the price of the resting order.

The incoming order accepts the resting order's price when the trade executes.

### Partial and complete fills

If the resting order has sufficient quantity, its quantity is reduced and the incoming order is completely filled.

If the incoming order is larger, the resting order is completely consumed. The remaining incoming quantity continues matching against the next best order.

If no compatible order remains, the unfilled quantity of a LIMIT order becomes a resting order.

A MARKET order should not become a resting order. Any unfilled quantity is discarded after available liquidity is exhausted.

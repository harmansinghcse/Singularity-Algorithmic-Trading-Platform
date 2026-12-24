# C++ Backtesting Engine

The `backtester` module is the core simulation engine of the **Singularity Algorithmic Trading Platform**.

It simulates historical stock-market trading by allowing multiple independent trading bots to execute strategies against historical market data.

The engine is written in **C++20**, with an emphasis on performance, modularity, and extensibility.

## Responsibilities

- Load historical stock-market data from CSV files.
- Maintain a consistent representation of market history.
- Provide historical market information to trading strategies.
- Execute trading bots against historical data.
- Process BUY and SELL orders.
- Maintain individual bot portfolios.
- Calculate portfolio performance.
- Generate backtesting results.

## Architecture

The backtester follows a modular, object-oriented architecture.

```text
                  Backtesting Engine
                         |
              +----------+----------+
              |                     |
            Market                Engine
              |                     |
       Historical Data          Trading Bots
                                    |
                              +-----+-----+
                              |           |
                           Strategy    Portfolio
                              |
                         Generated Orders
                              |
                           Execution
                              |
                         Updated Portfolio
```

### Core Components

#### 1. Market

Responsible for loading and managing historical stock-market data.

- Reads stock data from CSV files.
- Maintains trading dates.
- Stores OHLCV records for each stock.
- Provides historical market data to the engine.
- Provides current-day prices for order execution.

#### 2. Engine

Coordinates the backtesting process.

- Manages trading bots.
- Advances the simulation through trading dates.
- Provides market information to bots.
- Collects generated orders.
- Processes orders and updates portfolios.
- Coordinates the execution of the simulation.

#### 3. Bot

Represents an independent trading participant.

Each bot contains:

- A trading strategy.
- An individual portfolio.
- Its own identity and configuration.

Bots generate orders based on their strategy and available market information.

#### 4. Strategy

Defines the decision-making logic of a trading bot.

A strategy receives market information and portfolio state, then generates orders.

Strategies can use historical price information and calculate indicators to make trading decisions.

#### 5. Portfolio

Maintains the financial state of an individual bot.

It tracks:

- Available cash.
- Stock holdings.
- Portfolio value.

Each bot maintains its own portfolio, independent of other bots.

## Market Data Format

The engine consumes individual CSV files for each stock.

Expected directory structure:

```text
backtester/
└── data/
    ├── RELIANCE.csv
    ├── TCS.csv
    ├── INFY.csv
    └── ...
```

Expected CSV format:

```csv
Date,Open,High,Low,Close,Volume
2020-01-01,....,....,....,....,....
2020-01-02,....,....,....,....,....
```

All stock files are expected to follow a common trading-date sequence.

## Backtesting Workflow

1. Load historical market data.
2. Initialize trading bots and their portfolios.
3. Advance through historical trading dates.
4. Construct the market view available for the current date.
5. Allow each bot to generate orders.
6. Process SELL orders before BUY orders.
7. Execute valid orders and update portfolios.
8. Repeat until the historical dataset is exhausted.
9. Generate and save backtesting results.

## Preventing Look-Ahead Bias

The engine is designed to prevent strategies from accessing future market information.

- Strategies should only receive historical data up to the current simulation date.
- Current-day execution prices must follow the defined execution model.
- Future OHLCV values must never be exposed to a strategy.

This is essential for producing meaningful backtesting results.

## Technology

- **C++20** — backtesting engine.
- **STL** — containers, algorithms, and data management.
- **CMake** — build system.
- **CSV** — historical market-data interface.
- **GoogleTest** — unit testing.

## Building

Build the project from the repository root:

```bash
cmake -S . -B build
cmake --build build
```

The backtester executable is generated according to the configured CMake build directory.

## Design Principles

- **Modularity:** Market, Engine, Bot, Strategy, and Portfolio have separate responsibilities.
- **Performance:** Efficient data structures and minimal unnecessary copying.
- **Extensibility:** New strategies and bots can be introduced without redesigning the engine.
- **Separation of concerns:** Data collection is handled independently by the Python pipeline.
- **Reproducibility:** Identical market data, configurations, and strategies should produce reproducible results.

## Project Status

The backtesting engine is under active development. Its architecture is designed to support multiple bots, historical market simulation, order execution, and performance evaluation.

Future improvements may include additional technical indicators, more advanced execution models, performance metrics, and larger-scale simulations.

# Data Collection Pipeline

The `data_pipeline` module is responsible for collecting and preprocessing historical stock-market data for the **Singularity Algorithmic Trading Platform**.

It uses Python for data acquisition and processing, while the C++ backtesting engine consumes the resulting CSV files.

## Responsibilities

- Download historical NSE Bhavcopy data.
- Extract daily stock price and volume information.
- Select stocks for the backtesting dataset.
- Normalize and validate the collected data.
- Generate individual CSV files for each stock.
- Ensure that all stocks follow a consistent trading-date index.

## Data Source

The pipeline uses NSE historical Bhavcopy data.

The initial collection covers **2020–2024**.

The following fields are extracted:

| Bhavcopy Field | Description         |
| -------------- | ------------------- |
| `TradDt`       | Trading date        |
| `TckrSymb`     | Stock symbol        |
| `OpnPric`      | Opening price       |
| `HghPric`      | Highest price       |
| `LwPric`       | Lowest price        |
| `ClsPric`      | Closing price       |
| `TtlTradgVol`  | Total traded volume |

## Processing Workflow

### 1. Data Collection

Download the historical Bhavcopy files and organize them by year.

```text
bhavcopy/
├── 2020/
├── 2021/
├── 2022/
├── 2023/
└── 2024/
```

### 2. Data Extraction

Read the downloaded Bhavcopy files and extract the required fields.

The extracted records are grouped by stock symbol.

### 3. Stock Selection

The initial dataset is selected from a larger pool of available stocks.

The planned selection process is:

1. Randomly select approximately 500 stocks.
2. Normalize their historical data.
3. Calculate data availability for each stock.
4. Retain stocks with at least 80% historical data availability.

This helps avoid including stocks with excessively incomplete historical records.

### 4. Date Normalization

All stocks must follow a common trading-date sequence.

- Weekends are excluded.
- Trading dates are maintained consistently across stocks.
- Missing stock records for a trading date are represented using a designated missing-data marker.

This ensures that the index of a stock's daily records corresponds to the same trading date across the dataset.

### 5. CSV Generation

The final dataset is exported as individual CSV files, one per stock.

Expected output structure:

```text
data/
├── RELIANCE.csv
├── TCS.csv
├── INFY.csv
├── HDFCBANK.csv
└── ...
```

Expected CSV format:

```csv
Date,Open,High,Low,Close,Volume
2020-01-01,....,....,....,....,....
2020-01-02,....,....,....,....,....
2020-01-03,....,....,....,....,....
```

The exact missing-data representation must remain consistent with the C++ market loader.

## Integration With the Backtester

The generated CSV files are consumed by the C++ backtesting engine.

The data pipeline and backtester are independent components:

```text
NSE Bhavcopy
     |
     v
Python Data Pipeline
     |
     v
Processed Stock CSV Files
     |
     v
C++ Market Loader
     |
     v
Backtesting Engine
```

The Python pipeline handles data collection and preprocessing. The C++ engine handles market loading, strategy execution, order processing, and portfolio calculations.

No Python runtime is required by the C++ backtester.

## Technology

- **Python** — data collection and preprocessing.
- **CSV** — intermediate and final data storage.
- **NSE Bhavcopy** — historical market-data source.

## Important Considerations

- The same trading-date sequence must be maintained across all stock files.
- Missing records must not silently shift the date-to-index mapping.
- Invalid or incomplete records should be handled during preprocessing.
- Generated market data should not be committed to Git.
- The output format must remain compatible with the C++ market loader.

## Project Status

The pipeline's intended design is to produce a consistent historical stock dataset for the C++ backtesting engine. Implementation details, execution commands, and validation procedures should be documented as the pipeline is finalized.

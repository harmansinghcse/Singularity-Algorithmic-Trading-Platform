# Validation Guidelines

- Record meaningful tests and validation results.
- Mention the component or feature being tested.
- Include the testing method and outcome.
- Record known failures or unresolved issues.
- Update this document when significant validation is performed.

# SINGULARITY – Data Validation Report

## 1. Project Overview

**Project:** GENESIS 2.0 – SINGULARITY
**Dataset Period:** 1 January 2020 – 31 December 2025
**Selected Companies:** 50 NSE-listed companies
**Primary Data Source:** Yahoo Finance through yfinance
**Data Frequency:** Daily

This document records the data acquisition, processing and validation activities performed for the SINGULARITY historical market data pipeline.

## 2. Dataset Summary

| Metric | Result |
|---|---:|
| Selected companies | 50 |
| Total price records | 64,434 |
| Dataset start date | 2020-01-01 |
| Dataset end date | 2025-12-31 |
| Duplicate date-symbol records | 0 |
| Missing values in final dataset | 0 |
| Stocks passing basic OHLCV integrity checks | 50 |

Some companies have shorter historical records because they were listed after the beginning of the study period.

## 3. Data Acquisition

Historical daily price data was acquired using the Python `yfinance` library.

Configuration:
- `auto_adjust=False`
- `actions=True`
- Start date: 2020-01-01
- End date: 2026-01-01 (exclusive)

Individual stock files are stored locally under `data/raw/prices/`.

The combined historical dataset is stored at:

`data/final/prices_2020_2025.csv`

Yahoo Finance is an unofficial data source. Its historical records have not been fully cross-verified against official NSE bhavcopy files.

## 4. Corporate Action Validation

Corporate action records were collected separately.

Files:
- `data/processed/corporate_actions.csv`
- `data/processed/corporate_action_status.csv`

Results:
- Total corporate action records: 369
- Dividend records: 354
- Stock split records: 15
- Companies with recorded corporate actions: 45

All 15 recorded split factors matched the corresponding Yahoo Finance split-event factors.

Price continuity checks suggest that Yahoo Finance OHLC history is already split-adjusted. Manual split adjustment has therefore not been applied again to avoid double adjustment.

**Limitation:** The volume adjustment convention has not been independently verified against official NSE data. Adjusted Close is retained separately and is not used as the Contract 1 Close field.

## 5. Market Calendar Validation

Calendar files:
- `data/processed/market_calendar.csv`
- `data/processed/market_calendar_corrected.csv`
- `data/reference/nse_holidays.csv`

The corrected calendar contains 1,488 expected trading sessions.

Targeted corrections included:
- 28 June 2023
- 29 June 2023
- 22 January 2024
- 20 May 2024
- 20 November 2024
- 1 February 2025
- 12 November 2023 (Diwali Muhurat session)

**Limitation:** The complete six-year calendar has not been independently verified against every official NSE circular.

## 6. Price Integrity Checks

The following checks were performed:
- Missing OHLCV values
- Non-positive OHLC prices
- Negative trading volume
- Invalid OHLC relationships
- Duplicate date-symbol records

Results:

| Validation | Result |
|---|---:|
| Records checked | 64,434 |
| Missing-value issues | 0 |
| Invalid OHLC relationships | 0 |
| Non-positive prices | 0 |
| Negative volume records | 0 |
| Duplicate date-symbol records | 0 |

Detailed output: `reports/price_integrity_issues.csv`

## 7. Trading Session Coverage

Expected trading sessions were compared with available Yahoo Finance records, beginning from each company's first available data date.

Results:
- Companies checked: 50
- Companies with at least one missing expected session: 45
- Total missing stock-session records: 46
- Unexpected dates identified: 0

Missing records:
- 44 companies: 12 November 2023 (Muhurat session)
- BIRET: 15 March 2024
- IGIL: 1 February 2025

These records are classified as source coverage gaps. No missing prices have been imputed.

The BIRET and IGIL dates require official NSE bhavcopy verification before concluding whether these are actual Yahoo Finance omissions.

Reports:
- `reports/session_coverage_report.csv`
- `reports/data_exceptions.csv`

## 8. Contract 1 Dataset Export

Final export location:

`data/final/prices.csv`

Required columns:

`date,ticker,open,high,low,close,volume`

Validation results:
- Total records: 64,434
- Distinct tickers: 50
- Missing values: 0
- Duplicate date-ticker combinations: 0
- Invalid OHLC relationships: 0
- Non-positive prices: 0
- Negative volume: 0

The extended dataset is retained separately as `data/final/prices_2020_2025.csv`.

## 9. Known Limitations

1. Yahoo Finance is an unofficial data source.
2. Full historical data has not been cross-verified against official NSE bhavcopy records.
3. The 46 missing stock-session records remain unresolved.
4. The complete six-year trading calendar requires comprehensive official verification.
5. Split-adjusted OHLC prices are inferred from continuity checks; volume adjustment has not been independently established.
6. Dividend, merger, demerger and other corporate action treatment may require further investigation.
7. Historical source data may be revised.

These limitations must be considered before using the dataset for research or backtesting.

## 10. Reproducibility

The repository contains Python scripts for:
- Company universe selection
- Historical price acquisition
- Corporate action acquisition
- Market calendar preparation
- Dataset rebuilding
- Price integrity validation
- Corporate action validation
- Session coverage validation
- Contract 1 export

Python dependencies are specified in `requirements.txt`.

Private datasets and generated reports are maintained outside the public Git repository.

## 11. Overall Validation Status

**Basic structural and price integrity checks: PASSED**

**Trading session coverage: PARTIALLY RESOLVED**

**Official NSE source-level verification: PENDING**

This report reflects the checks actually performed and identifies the remaining work transparently.

## Validation Records

### Historical Price Integrity

- **Date:** 2026-12-21
- **Component:** Historical Price Dataset
- **Validation:** OHLCV integrity checks.
- **Method:** Executed price_integrity_check.py.
- **Result:** Passed.
- **Notes:** 64,434 records across 50 companies. No missing values, invalid OHLC relationships, non-positive prices, negative volumes or duplicate records.

### Corporate Actions

- **Date:** 2026-12-21
- **Component:** Corporate Action Dataset
- **Validation:** Corporate action records and split factors.
- **Method:** Executed corporate action validation and Yahoo split-event verification scripts.
- **Result:** Passed for recorded checks.
- **Notes:** 369 corporate action records and 15 matching split factors. Independent NSE verification remains pending.

### Trading Session Coverage

- **Date:** 2026-12-21
- **Component:** Market Session Coverage
- **Validation:** Expected trading dates against available records.
- **Method:** Executed session_coverage_check.py.
- **Result:** Partially resolved.
- **Notes:** 46 missing stock-session records remain. No missing prices were imputed.

### Contract 1 Export

- **Date:** 2026-12-21
- **Component:** Final Dataset Export
- **Validation:** Required columns and data integrity.
- **Method:** Executed create_contract1_export.py and checked the resulting CSV.
- **Result:** Passed.
- **Notes:** 64,434 records, 50 tickers and exactly seven required columns.

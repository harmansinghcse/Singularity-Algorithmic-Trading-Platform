# ORDER BOOK – VALIDATION REPORT

**Project:** Singularity Algorithmic Trading Platform  
**Module:** Exchange / Order Book  
**Owner:** Harman  
**Validator:** Mehar  
**Language:** C++  
**Standard:** C++20  
**Compiler:** Microsoft Visual C++ 19.51.36248  
**Validation Type:** Independent Edge Case Validation

---

## 1. Objective

The objective of this validation is to independently verify the correctness of the C++ Order Book implementation.

The validation covers price matching, price-time priority, partial and complete fills, MARKET orders, cancellation, order ID management, multiple symbols, and internal data structure consistency.

The implementation is tested without directly modifying the owner's source code.

## 2. Validation Environment

| Component | Details |
|---|---|
| Language | C++ |
| Standard | C++20 |
| Compiler | MSVC 19.51.36248 |
| Operating System | Windows |
| Build System | Direct MSVC compilation |
| Test Location | exchange/validation/ |

## 3. Test Results

| Test IDs | Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| FIFO-001 | Two SELL orders at the same price | Earliest seller executes first | Seller 101 executed first | PASS |
| FIFO-002 | Partial-fill FIFO priority | Partially filled earliest seller retains priority | Seller 201 executed 4 shares with buyer 203 and 6 shares with buyer 204 | PASS |
| MATCH-001 | Equal BUY and SELL prices | BUY and SELL orders at the same price should execute completely | Buyer 302 purchased 8 shares from seller 301 at ₹150. Both orders were completely filled. | PASS |
| MATCH-002 | BUY price greater than SELL price | BUY at ₹110 should match SELL at ₹100, with execution at the resting SELL price of ₹100 | Buyer 402 purchased 10 shares from seller 401 at ₹100. | PASS |
| MATCH-003 | BUY price lower than SELL price | BUY at ₹95 must not match SELL at ₹100 | No trade was recorded. Remaining resting orders were not independently inspected in this test. | PASS (matching rule only) |
| MATCH-004 | Equal-price SELL matching | Incoming SELL at ₹200 should match resting BUY at ₹200 | Seller 602 sold 7 shares to buyer 601 at ₹200. Both orders were completely filled. | PASS |
| MATCH-005 | SELL price lower than BUY price | Incoming SELL at ₹200 should match resting BUY at ₹210, with execution at ₹210 | Seller 702 sold 8 shares to buyer 701 at ₹210. Both orders were completely filled. | PASS |
| MATCH-006 | SELL price greater than BUY price | SELL at ₹200 must not match BUY at ₹190 | No trade was recorded. Remaining resting orders were not independently inspected in this test. | PASS (matching rule only) |
| MATCH-007 | Different symbols must not match | RELIANCE SELL and TCS BUY must not execute against each other | No trade was recorded. Remaining orders were not independently inspected in this test. | PASS (matching rule only) |
| MATCH-008 | Partial quantity matching | BUY order for 6 shares should partially fill resting SELL order of 10 shares | Buyer 1002 purchased 6 shares from seller 1001 at ₹100. Remaining 4 shares were not independently inspected. | PASS (trade execution) |
| MATCH-009 | Incoming quantity greater than resting quantity | BUY order for 7 shares should match multiple resting SELL orders while maintaining FIFO | Buyer 1103 purchased 4 shares from seller 1101 and 3 shares from seller 1102, both at ₹100. Remaining 2 shares were not independently inspected. | PASS (trade execution and FIFO sequence) |
| MATCH-010 | Incoming quantity smaller than resting quantity | BUY order for 3 shares should partially fill the earliest resting SELL order of 10 shares | Buyer 1203 purchased 3 shares from seller 1201 at ₹100. Seller 1202 was not matched. Remaining quantities were not independently inspected. | PASS (trade execution and FIFO sequence) |
| MATCH-011 | Market BUY order execution | MARKET BUY should execute against the lowest-priced available SELL order | Buyer 1303 purchased 5 shares from seller 1302 at ₹100. The higher-priced SELL order at ₹105 was not matched. Remaining book state was not independently inspected. | PASS (trade execution and price priority) |
| MATCH-012 | Market SELL order execution | MARKET SELL should execute against the highest-priced available BUY order | Seller 1403 sold 5 shares to buyer 1402 at ₹200. The lower-priced BUY order at ₹195 was not matched. Remaining book state was not independently inspected. | PASS (trade execution and price priority) |
| MATCH-013 | Market order with insufficient liquidity | MARKET BUY for 10 shares should execute available 6 shares and discard the unfilled remainder | Buyer 1502 purchased 6 shares from seller 1501 at ₹100. The remaining 4 shares were not executed. Discard behaviour is supported by code inspection. | PASS (trade execution; remainder handling by code inspection) |
| MATCH-014 | Market BUY without SELL liquidity | MARKET BUY should not execute when no SELL orders are available | No trade was recorded. The program completed normally. Non-resting behaviour is supported by code inspection. | PASS (matching rule; remainder handling by code inspection) |
| MATCH-015 | Market SELL without BUY liquidity | MARKET SELL should not execute when no BUY orders are available | No trade was recorded. The program completed normally. Non-resting behaviour is supported by code inspection. | PASS (matching rule; remainder handling by code inspection) |
| MATCH-016 | Multiple price levels and best-price priority | MARKET BUY for 8 shares should consume the lowest-priced SELL orders first across multiple price levels | Buyer 1804 purchased 5 shares from seller 1803 at ₹98 and 3 shares from seller 1802 at ₹100. Seller 1801 at ₹105 was not matched. Remaining quantities were not independently inspected. | PASS (execution and price priority) |
| MATCH-017 | Multiple BUY price levels and best-price priority | MARKET SELL for 8 shares should consume the highest-priced BUY orders first across multiple price levels | Seller 1904 sold 5 shares to buyer 1903 at ₹205 and 3 shares to buyer 1902 at ₹200. Buyer 1901 at ₹195 was not matched. Remaining quantities were not independently inspected. | PASS (execution and price priority) |
| MATCH-018 | LIMIT BUY price priority | Incoming LIMIT SELL should execute against the highest-priced eligible resting BUY orders first | Seller 2004 sold 5 shares to buyer 2003 at ₹205 and 3 shares to buyer 2002 at ₹200. Buyer 2001 at ₹195 was not matched. Remaining quantities were not independently inspected. | PASS (execution and price priority) |
| MATCH-019 | LIMIT SELL price priority | Incoming LIMIT BUY should execute against the lowest-priced eligible resting SELL orders first | Buyer 2104 purchased 5 shares from seller 2103 at ₹98 and 3 shares from seller 2102 at ₹100. Seller 2101 at ₹105 was not matched. Remaining quantities were not independently inspected. | PASS (execution and price priority) |
| MATCH-020 | Market BUY across multiple price levels with insufficient liquidity | MARKET BUY for 12 shares should consume all 9 available shares in ascending SELL-price order and discard the remaining quantity | Buyer 2204 purchased 2 shares from seller 2203 at ₹98, 4 shares from seller 2202 at ₹100, and 3 shares from seller 2201 at ₹105. Total executed: 9 shares. Remaining 3 shares were not executed; discard behaviour is supported by code inspection. | PASS (execution and price priority; remainder handling by code inspection) |
| CANCEL-001 | Cancel existing resting order | Cancelling an existing SELL order should prevent subsequent matching against it | Order 3001 was successfully cancelled. A subsequent BUY order at ₹100 generated no trade. Remaining order-book state was not independently inspected. | PASS (cancellation and matching behaviour) |
| CANCEL-002 | Cancel nonexistent order ID | Cancelling a nonexistent order should fail safely without affecting valid resting orders | Cancellation of order 9999 failed with the expected message. The program continued normally, and buyer 3102 purchased 5 shares from seller 3101 at ₹100. | PASS |
| CANCEL-003 | Cancel partially filled order | A partially filled order should allow cancellation of its remaining quantity | Seller 3201 initially sold 4 shares to buyer 3202 at ₹100. Order 3201 was then cancelled. No subsequent trade occurred with buyer 3203. Remaining book state was not independently inspected. | PASS (partial execution and cancellation behaviour) |
| CANCEL-004 | Cancel best-priced order | After cancelling the lowest-priced SELL order, the next lowest-priced SELL order should become the best available order | Seller 3301 at ₹100 was cancelled. Buyer 3304 subsequently purchased 5 shares from seller 3302 at ₹105. Seller 3303 at ₹110 was not matched. | PASS (cancellation and best-price update) |
| ID-001 | Duplicate order IDs | The order book should reject a second resting order using an existing order ID | Two SELL orders were submitted using ID 4001. No duplicate-ID rejection was reported. Cancellation printed ORDER CANCELLED: 4001, and no subsequent trade was recorded. Internal remaining order state was not directly inspected. | FAIL — duplicate ID validation missing |
| ID-002 | Reuse order ID after cancellation | An order ID should not be reused after its original order has been cancelled | Order 4101 was cancelled and subsequently accepted again for a new SELL order at ₹105. Buyer 4102 purchased 5 shares from seller 4101 at ₹105. | FAIL — session-wide ID uniqueness not enforced |
| ID-003 | Reuse order ID after full execution | An order ID should not be reused after its original order has been completely executed | Original order 4201 was fully executed against buyer 4202 at ₹100. A new order using ID 4201 was accepted and subsequently executed against buyer 4203 at ₹105. | FAIL — session-wide ID uniqueness not enforced |
| ID-004 | Cancellation after duplicate ID insertion | Duplicate order IDs should be rejected, and cancellation should not leave inaccessible or inconsistent resting orders | Two SELL orders were submitted using ID 4301 at ₹100 and ₹105. Cancellation printed ORDER CANCELLED: 4301. Subsequent BUY orders at both price levels produced no trades. Internal order-list state was not directly inspected. | FAIL — duplicate-ID consistency concern |
| ID-005 | Duplicate ID with independent control order | Cancelling duplicate ID orders should not affect an unrelated uniquely identified resting order | Duplicate SELL orders used ID 4401. A separate SELL order 4402 at ₹110 was added. After cancelling ID 4401, BUY 4403 at ₹110 produced no trade. | FAIL — unrelated control order was not matched |
| CANCEL-005 | Cancel resting BUY order | Cancelling the highest-priced BUY order should prevent subsequent matching against it | BUY order 5001 at ₹200 was successfully cancelled. A subsequent SELL order at ₹200 generated no trade because the remaining BUY order was priced at ₹190. | PASS (cancellation and matching behaviour) |
| CANCEL-006 | Cancel best-priced BUY order | After cancelling the highest-priced BUY order, the next highest-priced BUY order should become the best available order | BUY order 5101 at ₹205 was cancelled. Seller 5104 subsequently sold 5 shares to buyer 5102 at ₹200. Buyer 5103 at ₹195 was not matched. | PASS (cancellation and best-price update) |
| CANCEL-007 | Cancellation should not affect another symbol | Cancelling an order for one symbol should not affect independent orders for another symbol | RELIANCE order 5201 was cancelled. The independent INFY SELL order 5202 successfully matched INFY BUY order 5203 for 5 shares at ₹200. | PASS (symbol isolation) |
| EDGE-001 | Multiple partial fills across resting orders | An incoming BUY order should consume multiple same-price resting SELL orders in FIFO order until its quantity is filled | Buyer 6103 purchased 4 shares from seller 6101 and 3 shares from seller 6102, both at ₹100. Total executed quantity was 7 shares. | PASS (multi-order execution and FIFO priority) |
| EDGE-002 | Partial fill retention across incoming orders | A partially filled resting SELL order should retain its remaining quantity and match a subsequent incoming BUY order | Buyer 6202 purchased 4 shares from seller 6201 at ₹150. Subsequently, buyer 6203 purchased the remaining 6 shares from seller 6201 at ₹150. | PASS (partial-fill retention and subsequent matching) |
| EDGE-003 | FIFO priority after partial fill | A partially filled resting SELL order should retain priority over later orders at the same price | Buyer 6303 purchased 4 shares from seller 6301. Buyer 6304 subsequently purchased the remaining 6 shares from seller 6301, followed by 2 shares from seller 6302. All executions occurred at ₹100. | PASS (FIFO priority after partial fill) |
| EDGE-004 | Market order remainder handling | A MARKET BUY order should execute available liquidity and discard its unfilled remainder instead of resting in the order book | Buyer 6402 purchased 6 shares from seller 6401 at ₹150. A subsequent SELL order 6403 generated no additional trade. | PASS (market order remainder handling) |
| EDGE-005 | Cross-symbol matching isolation | Orders belonging to different symbols must never execute against each other | RELIANCE SELL order 6501 did not match INFY BUY order 6502. The subsequent RELIANCE BUY order 6503 successfully purchased 5 shares from seller 6501 at ₹100. | PASS (cross-symbol matching prevention) |

## 4. Bugs Identified

### BUG-001: Duplicate Order ID Validation Missing

**Severity:** High

**Test IDs:** ID-001, ID-002, ID-003, ID-004, ID-005

**Description:**
The order book does not reject duplicate order IDs. Multiple resting orders can be submitted with the same ID.

**Technical observation:**
The `OrderIdIndex` unordered map uses the order ID as its key. Inserting another order with an existing ID can overwrite the previous iterator reference, creating inconsistency between the order list and the ID index.

**Observed behaviour:**
Two SELL orders were submitted using ID 4001. The implementation did not report a duplicate-ID rejection. A cancellation request for ID 4001 printed `ORDER CANCELLED: 4001`.

**Expected behaviour:**
The order book should reject any new order whose ID has already been used during the current session.

**Recommendation:**
Validate order ID uniqueness before inserting an order into the resting order list or updating `OrderIdIndex`. Maintain session-wide ID uniqueness so cancelled or fully executed IDs cannot be reused.

**Additional finding from ID-002:**

The implementation also permits reuse of an order ID after cancellation. Once an order is cancelled, its entry is removed from `OrderIdIndex`, and no historical ID tracking prevents the same ID from being submitted again.

This confirms that session-wide order-ID uniqueness is not enforced.

**Additional finding from ID-003:**

The implementation permits reuse of an order ID after its original order has been fully executed. Once a resting order is completely filled, its entry is removed from `OrderIdIndex`, allowing the same ID to be submitted again.

This confirms that order-ID uniqueness is not maintained throughout the trading session, including after full execution.

**Additional finding from ID-004:**

After two resting SELL orders were submitted using the same ID 4301, a cancellation request printed `ORDER CANCELLED: 4301`. Subsequent BUY orders at both original price levels produced no trades.

The test indicates potentially inconsistent order-book behaviour after duplicate-ID insertion. The internal linked-list state was not directly inspected, so the exact remaining-order state requires further investigation.

**Additional finding from ID-005:**

A uniquely identified control SELL order (ID 4402, 4 shares at ₹110) was added alongside duplicate-ID orders. After cancelling ID 4401, a compatible BUY order (ID 4403, 4 shares at ₹110) produced no trade.

This demonstrates that duplicate-ID insertion and cancellation can interfere with subsequent matching of an unrelated order. The precise internal cause requires further investigation.

## 5. Overall Validation Status

**Validation Status: COMPLETED — WITH KNOWN DEFECTS**

A total of 39 test scenarios were executed during independent validation.

| Result | Count |
|---|---:|
| PASS | 34 |
| FAIL | 5 |
| Total | 39 |

### Summary

The Order Book implementation successfully demonstrated the tested price matching, price-time priority, partial fills, market order execution, cancellation, and multiple-symbol isolation behaviours.

Five failures were identified in the order ID management tests (ID-001 to ID-005), relating to missing session-wide duplicate order ID validation and observed order-book consistency concerns.

These findings are documented under BUG-001.

### Final Assessment

The implementation has completed the planned independent validation scenarios. The identified defects are documented for the owner's review and subsequent resolution.

This report records the observed test results and does not certify the implementation as completely defect-free.
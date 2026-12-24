# Order book design

Owner: [Harman] | Validator: [Mehar]

## Inputs

What one row means, units, how IDs work, what counts as a bad row.

Example of row :-
L A S 102 4,  
here
L = LIMIT ORDER,
A = BOT,
S = SELL ORDER,
102 = PRICE,
4 = AMOUNT

## How the book is stored

Draw both sides after event 4. How do you find the best price? How do you find an order by ID to cancel it?

The order is stored in an order struct, the book is a vector of the order structs.

## Why this structure

What else did you consider, and why not? How many orders do you look at to find the best price?

## Matching rules

When does an incoming order trade? Who goes first at the same price? What price does a fill use?
What happens to what's left of a limit order, and of a market order?

## Cancels and bad input

Unknown ID, already filled, already cancelled, reused ID, empty book.

## What Week 2 has to add

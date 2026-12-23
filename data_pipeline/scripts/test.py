import random

with open("data/stocks/selected_stocks.txt") as f:
    existing_stocks = f.read().splitlines()

random_stocks = random.SystemRandom().sample(existing_stocks, 50)

for x in random_stocks:
    print(x)
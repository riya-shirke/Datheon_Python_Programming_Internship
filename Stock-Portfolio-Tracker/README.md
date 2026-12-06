# Stock Portfolio Performance Tracker

A simple Python program that tracks stock investments. You enter the stocks you bought, and it shows how much profit or loss you have made.

## What the program does
- Asks for the stock symbol, the buy price and the number of shares
- Gets the current price of each stock
- Calculates the total money invested and the current value
- Shows the profit or loss (in %) for each stock
- Saves the results in a file called `portfolio_summary.csv`

## Files in this project
- `portfolio.py` : the main program
- `sp500.csv` : list of S&P 500 companies, used to check the stock symbols
- `portfolio_summary.csv` : created by the program after it runs

## How to run
1. Install Python 3.
2. Install the yfinance library (used for current prices):
   ```
   pip install yfinance
   ```
3. Run the program:
   ```
   python portfolio.py --prices sp500.csv
   ```
4. Enter your stocks when asked, for example:
   ```
   Ticker symbol: AAPL
   Buy price per share: 150
   Number of shares: 10
   ```
5. Press Enter on an empty ticker line to see the results.

## Formulas used
- Invested amount = shares x buy price
- Current value = shares x current price
- Profit/Loss = current value - invested amount
- Profit/Loss % = (profit or loss / invested amount) x 100

## Concepts used
- Dictionary to store the stock details
- Loops and functions
- Reading and writing CSV files with the `csv` module
- Taking user input and checking it

## Author
Riya Shirke
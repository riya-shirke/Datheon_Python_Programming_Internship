"""
Stock Portfolio Performance Tracker
-----------------------------------
- Enter ticker, buy price and share quantity for each holding
- Validates tickers against the S&P 500 dataset (sp500.csv) and adds company/sector
- Looks up current prices (1: price column in CSV if any, 2: yfinance, 3: manual entry)
- Prints total invested, current value and % gain/loss per holding
- Appends a timestamped summary to portfolio_summary.csv

Usage:
    python portfolio.py                       # interactive
    python portfolio.py --prices sp500.csv    # use the S&P 500 dataset
    python portfolio.py --demo                # run with sample data
"""

import argparse
import csv
import os
import sys
from datetime import datetime

SUMMARY_FILE = "portfolio_summary.csv"
FIELDS = ["timestamp", "ticker", "company", "sector", "shares", "buy_price", "current_price",
          "invested", "current_value", "gain_loss", "gain_loss_pct"]

# Positions are stored as {ticker: {"shares": float, "buy_price": float}}
portfolio = {}


# ---------- S&P 500 dataset ----------
universe = {}  # {SYMBOL: {"company": ..., "sector": ...}}


def load_universe(path):
    """Load constituents (Symbol, Security, GICS Sector) from the S&P 500 CSV."""
    if not path or not os.path.exists(path):
        return
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = {c.lower().strip(): c for c in (reader.fieldnames or [])}
        s_col = next((cols[c] for c in ("symbol", "ticker") if c in cols), None)
        n_col = cols.get("security") or cols.get("name")
        g_col = cols.get("gics sector") or cols.get("sector")
        if not s_col:
            return
        for row in reader:
            sym = row[s_col].strip().upper()
            universe[sym] = {"company": row.get(n_col, "") if n_col else "",
                             "sector": row.get(g_col, "") if g_col else ""}


def yahoo_symbol(ticker):
    """Yahoo uses '-' where the dataset uses '.', e.g. BRK.B -> BRK-B."""
    return ticker.replace(".", "-")


# ---------- Price lookup ----------
def load_prices_from_csv(path):
    """Load {ticker: price} from a CSV. Column names are auto-detected."""
    prices = {}
    if not path or not os.path.exists(path):
        return prices
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = {c.lower().strip(): c for c in (reader.fieldnames or [])}
        t_col = next((cols[c] for c in ("ticker", "symbol", "code") if c in cols), None)
        p_col = next((cols[c] for c in ("price", "current_price", "close",
                                        "last", "adj close") if c in cols), None)
        if not t_col or not p_col:
            return prices  # e.g. constituents-only file: prices come from yfinance
        for row in reader:
            try:
                prices[row[t_col].strip().upper()] = float(row[p_col])
            except (ValueError, AttributeError):
                continue
    return prices


def fetch_live_price(ticker):
    """Try yfinance; return None if unavailable."""
    try:
        import yfinance as yf
        hist = yf.Ticker(yahoo_symbol(ticker)).history(period="1d")
        if not hist.empty:
            return float(hist["Close"].iloc[-1])
    except Exception:
        pass
    return None


def get_price(ticker, csv_prices, interactive=True):
    if ticker in csv_prices:
        return csv_prices[ticker]
    live = fetch_live_price(ticker)
    if live is not None:
        return live
    if interactive:
        return read_float(f"  Price for {ticker} not found. Enter current price: ")
    return None


# ---------- Input helpers ----------
def read_float(prompt, minimum=0.0):
    while True:
        try:
            value = float(input(prompt))
            if value <= minimum:
                print(f"  Value must be greater than {minimum}.")
                continue
            return value
        except ValueError:
            print("  Please enter a valid number.")


def collect_positions():
    print("Enter your holdings (leave ticker blank to finish).\n")
    while True:
        ticker = input("Ticker symbol: ").strip().upper()
        if not ticker:
            if portfolio:
                break
            print("  Add at least one holding.")
            continue
        if universe:
            if ticker in universe:
                print(f"  -> {universe[ticker]['company']} ({universe[ticker]['sector']})")
            else:
                print(f"  [warn] {ticker} is not in the S&P 500 dataset.")
        buy_price = read_float("  Buy price per share: ")
        shares = read_float("  Number of shares: ")
        if ticker in portfolio:  # merge using weighted average cost
            old = portfolio[ticker]
            total = old["shares"] + shares
            avg = (old["shares"] * old["buy_price"] + shares * buy_price) / total
            portfolio[ticker] = {"shares": total, "buy_price": avg}
        else:
            portfolio[ticker] = {"shares": shares, "buy_price": buy_price}


# ---------- Calculations ----------
def evaluate(csv_prices, interactive=True):
    rows = []
    for ticker, pos in portfolio.items():
        price = get_price(ticker, csv_prices, interactive)
        if price is None:
            print(f"[skip] No price available for {ticker}")
            continue
        invested = pos["shares"] * pos["buy_price"]
        value = pos["shares"] * price
        gain = value - invested
        pct = gain / invested * 100
        info = universe.get(ticker, {})
        rows.append({"ticker": ticker, "company": info.get("company", ""),
                     "sector": info.get("sector", ""), "shares": pos["shares"],
                     "buy_price": pos["buy_price"], "current_price": price,
                     "invested": invested, "current_value": value,
                     "gain_loss": gain, "gain_loss_pct": pct})
    return rows


def print_report(rows):
    header = (f"{'Ticker':<8}{'Shares':>9}{'Buy':>11}{'Now':>11}"
              f"{'Invested':>13}{'Value':>13}{'P/L':>12}{'P/L %':>9}")
    line = "=" * len(header)
    print("\n" + line)
    print("PORTFOLIO PERFORMANCE".center(len(header)))
    print(line)
    print(header)
    print("-" * len(header))
    for r in rows:
        print(f"{r['ticker']:<8}{r['shares']:>9.2f}{r['buy_price']:>11.2f}"
              f"{r['current_price']:>11.2f}{r['invested']:>13.2f}"
              f"{r['current_value']:>13.2f}{r['gain_loss']:>+12.2f}"
              f"{r['gain_loss_pct']:>+8.2f}%")
    print("-" * len(header))
    inv = sum(r["invested"] for r in rows)
    val = sum(r["current_value"] for r in rows)
    gain = val - inv
    pct = gain / inv * 100 if inv else 0
    print(f"{'TOTAL':<8}{'':>9}{'':>11}{'':>11}{inv:>13.2f}{val:>13.2f}"
          f"{gain:>+12.2f}{pct:>+8.2f}%")
    print(line)
    return inv, val, gain, pct


# ---------- Persistence ----------
def save_summary(rows, totals, path=SUMMARY_FILE):
    """Append this run to the CSV log (header written once)."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_file = not os.path.exists(path) or os.path.getsize(path) == 0
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        for r in rows:
            writer.writerow({"timestamp": ts, **{k: (round(v, 2) if isinstance(v, float) else v)
                                                   for k, v in r.items()}})
        inv, val, gain, pct = totals
        writer.writerow({"timestamp": ts, "ticker": "TOTAL",
                         "invested": round(inv, 2), "current_value": round(val, 2),
                         "gain_loss": round(gain, 2), "gain_loss_pct": round(pct, 2)})
    print(f"\nSummary saved to '{path}'")


# ---------- Main ----------
def main():
    parser = argparse.ArgumentParser(description="Stock Portfolio Performance Tracker")
    parser.add_argument("--prices", help="S&P 500 dataset CSV (Symbol, Security, GICS Sector, ...)")
    parser.add_argument("--demo", action="store_true", help="run with sample holdings")
    args = parser.parse_args()

    load_universe(args.prices)
    csv_prices = load_prices_from_csv(args.prices)
    if args.prices:
        print(f"Loaded {len(universe)} S&P 500 companies from {args.prices}"
              f" ({len(csv_prices)} prices)")

    if args.demo:
        portfolio.update({
            "AAPL": {"shares": 10, "buy_price": 150.00},
            "MSFT": {"shares": 5, "buy_price": 300.00},
            "TSLA": {"shares": 8, "buy_price": 220.00},
        })
        csv_prices = csv_prices or {"AAPL": 190.50, "MSFT": 410.25, "TSLA": 205.10}
        interactive = False
    else:
        collect_positions()
        interactive = True

    rows = evaluate(csv_prices, interactive)
    if not rows:
        print("Nothing to report.")
        sys.exit(1)
    totals = print_report(rows)
    save_summary(rows, totals)


if __name__ == "__main__":
    main()
"""Stock portfolio tracker for the terminal."""

import csv
import logging
import math
from datetime import datetime
from pathlib import Path

try:
    import yfinance
except ImportError:
    yfinance = None

FOLDER = Path(__file__).parent
COMPANIES = FOLDER / "companies.csv"
PRICES = FOLDER / "prices.csv"
SUMMARY = FOLDER / "portfolio_summary.csv"

HEADINGS = [
    "Date", "Symbol", "Company", "Shares", "Buy Price", "Current Price",
    "Price Source", "Invested", "Value", "Gain or Loss", "Percent",
]


def load(path, column):
    """Read a CSV file and match each symbol with one of its columns."""
    with open(path, newline="", encoding="utf-8") as file:
        return {row["Symbol"]: row[column] for row in csv.DictReader(file)}


def number(question):
    """Keep asking until the user types a number above zero."""
    while True:
        text = input(question).strip().replace("$", "").replace(",", "")
        try:
            value = float(text)
        except ValueError:
            value = 0
        if value > 0 and math.isfinite(value):
            return value
        print("Please type a number above zero.")


def collect(companies):
    """Ask for each holding and keep them all in a dictionary."""
    holdings = {}
    while True:
        symbol = input("\nStock symbol, or done to finish: ").strip().upper()
        if symbol == "DONE":
            if holdings:
                return holdings
            print("Please add at least one stock first.")
        elif symbol not in companies:
            print("That symbol is not in the S&P 500 list. Please try again.")
        else:
            print(companies[symbol])
            price = number("Buy price for one share: ")
            shares = number("Number of shares: ")
            add(holdings, symbol, price, shares)


def add(holdings, symbol, price, shares):
    """Add a purchase. A second purchase of a stock gives an average price."""
    old = holdings.get(symbol, {"shares": 0, "price": 0})
    total = old["shares"] + shares
    cost = old["shares"] * old["price"] + shares * price
    holdings[symbol] = {"shares": total, "price": cost / total}


def live(symbol):
    """Get the latest price from Yahoo Finance, or None if that fails."""
    if yfinance is None:
        return None
    try:
        # Yahoo writes BRK.B as BRK-B.
        history = yfinance.Ticker(symbol.replace(".", "-")).history(period="5d")
        price = float(history["Close"].dropna().iloc[-1])
    except Exception:
        # The internet or Yahoo may be down, so the caller uses another price.
        return None
    return price if price > 0 and math.isfinite(price) else None


def lookup(symbol, samples):
    """Find a current price and say where it came from."""
    price = live(symbol)
    if price is not None:
        return price, "live"
    if symbol in samples:
        return float(samples[symbol]), "sample"
    print(f"\nNo price was found for {symbol}.")
    return number("Type its current price: "), "typed"


def change(invested, value):
    """Work out the gain or loss in dollars and in percent."""
    gain = value - invested
    return gain, gain / invested * 100


def evaluate(holdings, companies, samples):
    """Work out the value and the gain or loss of each holding."""
    results = []
    for symbol, holding in holdings.items():
        current, source = lookup(symbol, samples)
        invested = holding["shares"] * holding["price"]
        value = holding["shares"] * current
        gain, percent = change(invested, value)
        results.append({
            "Symbol": symbol,
            "Company": companies[symbol],
            "Shares": holding["shares"],
            "Buy Price": holding["price"],
            "Current Price": current,
            "Price Source": source,
            "Invested": invested,
            "Value": value,
            "Gain or Loss": gain,
            "Percent": percent,
        })
    return results


def total(results):
    """Add up all the holdings."""
    invested = sum(row["Invested"] for row in results)
    value = sum(row["Value"] for row in results)
    gain, percent = change(invested, value)
    return {
        "Symbol": "TOTAL",
        "Invested": invested,
        "Value": value,
        "Gain or Loss": gain,
        "Percent": percent,
    }


def report(results, overall):
    """Print the results as a table."""
    line = "=" * 88
    print()
    print(line)
    print("YOUR PORTFOLIO".center(88))
    print(line)
    print(f"{'Symbol':<8}{'Shares':>10}{'Buy':>12}{'Now':>12}{'Invested':>15}"
          f"{'Value':>15}{'Change':>10}  Price")
    for row in results:
        print(f"{row['Symbol']:<8}{row['Shares']:>10,.10g}{row['Buy Price']:>12,.2f}"
              f"{row['Current Price']:>12,.2f}{row['Invested']:>15,.2f}"
              f"{row['Value']:>15,.2f}{row['Percent']:>+9.2f}%  {row['Price Source']}")
    print(line)
    word = "gain" if overall["Gain or Loss"] >= 0 else "loss"
    print(f"Total invested: ${overall['Invested']:,.2f}")
    print(f"Value now: ${overall['Value']:,.2f}")
    print(f"Total {word}: ${abs(overall['Gain or Loss']):,.2f} "
          f"or {abs(overall['Percent']):.2f}%")
    if any(row["Price Source"] == "sample" for row in results):
        print("\nNote: prices marked sample are made up for practice. They are not real.")


def save(results, overall):
    """Add the results to the end of the summary file."""
    date = datetime.now().strftime("%Y-%m-%d %H:%M")
    fresh = not SUMMARY.exists() or SUMMARY.stat().st_size == 0
    with open(SUMMARY, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, HEADINGS)
        if fresh:
            writer.writeheader()
        for row in results + [overall]:
            tidy = {key: round(item, 4) if isinstance(item, float) else item
                    for key, item in row.items()}
            writer.writerow({"Date": date, **tidy})


def main():
    """Run the tracker."""
    # Hide the error messages from yfinance, because lookup handles a failure.
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    companies = load(COMPANIES, "Security")
    samples = load(PRICES, "Sample Price")

    print("Welcome to the stock portfolio tracker")
    print("Enter the stocks you own. Use symbols such as AAPL or MSFT.")
    holdings = collect(companies)

    print("\nLooking up prices.")
    results = evaluate(holdings, companies, samples)
    overall = total(results)
    report(results, overall)
    try:
        save(results, overall)
    except PermissionError:
        print(f"\nCould not save. Close {SUMMARY.name} if it is open and try again.")
    else:
        print(f"\nSaved to {SUMMARY.name}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nTracker stopped. Goodbye.")

# Import packages
import os
import sys

import pandas as pd
import yfinance as yf
from fredapi import Fred

# Naming data
ECONOMY = {"Growth": "INDPRO", "Inflation": "CPIAUCSL"}
INVESTMENTS = {"Stocks": "SPY", "Bonds": "TLT", "Gold": "GLD", "Commodities": "DBC"}

# Start dates
PRICES_START = "2006-02-01"
ECONOMY_START = "2004-01-01"


# Get economy data
def get_economy():
    key = os.environ.get("FRED_API_KEY", "").strip()
    if not key:
        sys.exit("No FRED key found. Save your key as FRED_API_KEY and try again.")

    fred = Fred(api_key=key)
    economy = pd.DataFrame({
        name: fred.get_series(code, observation_start=ECONOMY_START)
        for name, code in ECONOMY.items()
    })

    # One row per month, with a row for any missing month
    economy.index = economy.index.to_period("M")
    months = pd.period_range(economy.index[0], economy.index[-1], freq="M")
    return economy.reindex(months)


# Get investment prices
def get_prices():
    daily = yf.download(list(INVESTMENTS.values()), start=PRICES_START,
                        auto_adjust=True, progress=False)["Close"]

    # Check for failed downloads
    failed = [name for name, code in INVESTMENTS.items()
              if code not in daily or daily[code].isna().all()]
    if failed:
        sys.exit(f"Could not download prices for: {', '.join(failed)}. Try again later.")

    # Rename columns
    daily = daily.rename(columns={code: name for name, code in INVESTMENTS.items()})
    daily = daily[list(INVESTMENTS)]

    # Month-end prices
    monthly = daily.groupby(daily.index.to_period("M")).last()

    # Drop unfinished month
    this_month = pd.Timestamp.today().to_period("M")
    return monthly[monthly.index < this_month]


# Find missing numbers
def find_gaps(table):
    return [f"{name} {month}" for name in table
            for month in table.index[table[name].isna()]]


# Show results
if __name__ == "__main__":
    economy = get_economy()
    prices = get_prices()

    for title, table in [("The economy", economy), ("Prices", prices)]:
        print(f"\n{title}: {table.index[0]} to {table.index[-1]}, {len(table)} months")
        print(table.tail(4).round(2).to_string())
        print("Missing:", ", ".join(find_gaps(table)) or "nothing")

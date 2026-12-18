# Import packages
import pandas as pd

from get_data import get_economy

# Model settings
TREND_MONTHS = 6
DELAY_MONTHS = 1

# Naming regimes (growth speeding up, inflation speeding up)
REGIMES = {
    (True, False): "Goldilocks",
    (True, True): "Reflation",
    (False, True): "Stagflation",
    (False, False): "Slowdown",
}


# Calculate momentum
def get_momentum(economy):
    # Drop incomplete latest month
    economy = economy.loc[:economy.dropna().index[-1]]

    yearly_change = ((economy / economy.shift(12) - 1) * 100).iloc[12:]

    # Fill missing numbers
    yearly_change = yearly_change.ffill()

    trend = yearly_change.rolling(TREND_MONTHS).mean()
    momentum = (yearly_change - trend).dropna()

    # Publication delay
    momentum.index = momentum.index + DELAY_MONTHS
    return momentum


# Name each month
def name_regimes(momentum):
    speeding_up = momentum > 0
    names = [REGIMES[pair] for pair in zip(speeding_up["Growth"], speeding_up["Inflation"])]
    return pd.Series(names, index=momentum.index)


# Two-month wait
def confirm_regimes(signals):
    confirmed = [signals.iloc[0]]
    for previous, current in zip(signals, signals.iloc[1:]):
        confirmed.append(current if current == previous else confirmed[-1])
    return pd.Series(confirmed, index=signals.index)


# Put it together
def find_regimes(economy):
    table = get_momentum(economy)
    table["Signal"] = name_regimes(table)
    table["Regime"] = confirm_regimes(table["Signal"])
    return table


# Show results
if __name__ == "__main__":
    table = find_regimes(get_economy())

    print(table.tail(6).round(2).to_string())
    print(f"\nRegime now ({table.index[-1]}): {table['Regime'].iloc[-1]}")

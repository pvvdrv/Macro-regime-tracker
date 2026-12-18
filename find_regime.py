# Import packages
import pandas as pd

# Model settings
TREND_MONTHS = 6
DELAY_MONTHS = 1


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

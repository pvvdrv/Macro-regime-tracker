# Import packages
import pandas as pd

from find_regime import find_regimes
from get_data import get_economy, get_prices

# Portfolio settings
BASE_MIX = {"Stocks": 0.6, "Bonds": 0.4}
REGIME_SHARE = 0.2
START_VALUE = 100

# Matching investments
REGIME_INVESTMENTS = {
    "Goldilocks": "Stocks",
    "Reflation": "Commodities",
    "Stagflation": "Gold",
    "Slowdown": "Bonds",
}


# Portfolio weights
def get_weights(regime):
    weights = {name: share * (1 - REGIME_SHARE) for name, share in BASE_MIX.items()}
    investment = REGIME_INVESTMENTS[regime]
    weights[investment] = weights.get(investment, 0) + REGIME_SHARE
    return weights


# Mix returns together
def mix_returns(returns, weights):
    return sum(returns[name] * share for name, share in weights.items())


# Line up months
def line_up(regimes, prices):
    returns = prices.pct_change().iloc[1:]

    # Use last month's regime
    regimes = regimes.shift(1).reindex(returns.index)
    return regimes, returns


# Monthly results
def get_results(regimes, returns):
    return pd.DataFrame({
        "Regime portfolio": [mix_returns(returns.loc[month], get_weights(regime))
                             for month, regime in regimes.items()],
        "60/40 mix": mix_returns(returns, BASE_MIX),
        "S&P 500": returns["Stocks"],
    }, index=returns.index)


# Growth of $100
def get_values(results):
    values = START_VALUE * (1 + results).cumprod()
    values.loc[values.index[0] - 1] = START_VALUE
    return values.sort_index()


# Yearly growth
def yearly_growth(values):
    years = (len(values) - 1) / 12
    return ((values.iloc[-1] / values.iloc[0]) ** (1 / years) - 1) * 100


# Worst drop
def worst_drop(values):
    return ((values / values.cummax() - 1) * 100).min()


# Compare portfolios
def compare(values):
    return pd.DataFrame({
        "Yearly growth %": yearly_growth(values),
        "Worst drop %": worst_drop(values),
        "$100 became": values.iloc[-1],
    })


# Average return per regime
def regime_returns(regimes, returns):
    table = (returns * 100).groupby(regimes).mean()
    table.insert(0, "Months", regimes.value_counts())
    return table.reindex(list(REGIME_INVESTMENTS))


# Show results
if __name__ == "__main__":
    regimes = find_regimes(get_economy())["Regime"]
    regimes, returns = line_up(regimes, get_prices())
    values = get_values(get_results(regimes, returns))

    print(f"\n{returns.index[0]} to {returns.index[-1]}, {len(returns)} months\n")
    print(compare(values).round(1).to_string())
    print("\nAverage monthly return in each regime (%)\n")
    print(regime_returns(regimes, returns).round(2).to_string())

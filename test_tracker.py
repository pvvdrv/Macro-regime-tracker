# Import packages
import pandas as pd
import pytest

from find_regime import confirm_regimes, get_momentum, name_regimes
from portfolio import get_results, get_weights, line_up, worst_drop, yearly_growth


# Made-up months
def months(count, start="2020-01"):
    return pd.period_range(start, periods=count, freq="M")


# Made-up economy
def made_up_economy():
    index = months(30)
    return pd.DataFrame({
        "Growth": [100 + n for n in range(30)],
        "Inflation": [200 + n * n / 10 for n in range(30)],
    }, index=index, dtype=float)


# Regime names
def test_regime_names():
    momentum = pd.DataFrame({"Growth": [1, 1, -1, -1, 0], "Inflation": [-1, 1, 1, -1, 0]},
                            index=months(5))
    assert list(name_regimes(momentum)) == [
        "Goldilocks", "Reflation", "Stagflation", "Slowdown", "Slowdown"]


# Two-month wait
def test_two_month_wait():
    signals = pd.Series(["Goldilocks", "Reflation", "Reflation", "Slowdown", "Reflation"],
                        index=months(5))
    assert list(confirm_regimes(signals)) == [
        "Goldilocks", "Goldilocks", "Reflation", "Reflation", "Reflation"]


# Momentum formula
def test_momentum():
    economy = made_up_economy()
    growth = economy["Growth"]
    changes = [(growth.iloc[n] / growth.iloc[n - 12] - 1) * 100 for n in range(24, 30)]
    expected = changes[-1] - sum(changes) / 6
    assert get_momentum(economy)["Growth"].iloc[-1] == pytest.approx(expected)


# Publication delay
def test_one_month_delay():
    economy = made_up_economy()
    assert get_momentum(economy).index[-1] == economy.index[-1] + 1


# Missing number
def test_missing_number():
    economy = made_up_economy()
    inflation = economy["Inflation"].copy()
    economy.loc[economy.index[27], "Inflation"] = None

    changes = [(inflation.iloc[n] / inflation.iloc[n - 12] - 1) * 100 for n in range(24, 30)]
    changes[3] = changes[2]
    expected = changes[-1] - sum(changes) / 6
    assert get_momentum(economy)["Inflation"].iloc[-1] == pytest.approx(expected)


# Portfolio weights
@pytest.mark.parametrize("regime, expected", [
    ("Goldilocks", {"Stocks": 0.68, "Bonds": 0.32}),
    ("Reflation", {"Stocks": 0.48, "Bonds": 0.32, "Commodities": 0.20}),
    ("Stagflation", {"Stocks": 0.48, "Bonds": 0.32, "Gold": 0.20}),
    ("Slowdown", {"Stocks": 0.48, "Bonds": 0.52}),
])
def test_weights(regime, expected):
    weights = get_weights(regime)
    assert weights == pytest.approx(expected)
    assert sum(weights.values()) == pytest.approx(1)


# Last month's regime
def test_uses_last_months_regime():
    index = months(3)
    prices = pd.DataFrame({"Stocks": [100, 100, 100], "Bonds": [100, 100, 100],
                           "Gold": [100, 110, 110], "Commodities": [100, 100, 150]},
                          index=index, dtype=float)
    regimes = pd.Series(["Stagflation", "Reflation", "Goldilocks"], index=index)

    results = get_results(*line_up(regimes, prices))["Regime portfolio"]
    assert list(results.index) == list(index[1:])
    assert list(results) == pytest.approx([0.2 * 0.10, 0.2 * 0.50])


# README examples
def test_yearly_growth():
    values = pd.Series([100.0] * 120 + [200.0])
    assert yearly_growth(values) == pytest.approx(7.2, abs=0.05)


def test_worst_drop():
    values = pd.Series([100.0, 120.0, 90.0, 130.0])
    assert worst_drop(values) == pytest.approx(-25)

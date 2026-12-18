# Import packages
import pandas as pd
import pytest

from find_regime import confirm_regimes, get_momentum, name_regimes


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

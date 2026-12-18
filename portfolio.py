# Portfolio settings
BASE_MIX = {"Stocks": 0.6, "Bonds": 0.4}
REGIME_SHARE = 0.2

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

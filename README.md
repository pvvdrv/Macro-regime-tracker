# Macro Regime Tracker

A simple Python project that asks two questions about the US economy every month:

1. Is **growth** speeding up or slowing down?
2. Is **inflation** speeding up or slowing down?

The answers place the economy in one of four "regimes". Each regime is matched with one type of investment, and the project tests what would have happened if a portfolio had leaned towards that investment.

**The goal is to understand the economy better, not to beat the market.**

> **Status:** being built. The results, dashboard link and setup steps will be added as each part is finished.

---

## The Four Regimes

| Regime | Growth | Inflation | Leans towards | Why |
| :--- | :---: | :---: | :--- | :--- |
| **Goldilocks** | Speeding up | Slowing down | Stocks | Companies are growing and prices are under control. |
| **Reflation** | Speeding up | Speeding up | Commodities | Strong demand tends to push up the price of oil, metals and food. |
| **Stagflation** | Slowing down | Speeding up | Gold | Companies are squeezed, and many people use gold to protect their money. |
| **Slowdown** | Slowing down | Slowing down | Bonds | Interest rates often fall, which lifts the price of existing bonds. |

These are common patterns, not guarantees. Part of this project is checking how often they really held up.

---

## The Data

All of the data is free.

| What | Source | Code |
| :--- | :--- | :--- |
| Growth: US factory, mine and utility output | FRED | `INDPRO` |
| Inflation: prices paid by US consumers | FRED | `CPIAUCSL` |
| Stocks: the S&P 500 | Yahoo Finance | `SPY` |
| Bonds: long-term US government bonds | Yahoo Finance | `TLT` |
| Gold | Yahoo Finance | `GLD` |
| Commodities | Yahoo Finance | `DBC` |

FRED is the free database run by the Federal Reserve Bank of St. Louis. The test starts in 2006 because that is when the commodities fund (`DBC`) began trading.

---

## How It Decides

### Step 1: Yearly change

Compare this month with the same month last year.

```text
Yearly change (%) = (this month / same month last year - 1) x 100
```

*Example: a price index goes from 100 to 103 in a year. The yearly change is 3%.*

### Step 2: Trend

Take the average of the last 6 yearly changes, including this month's. This smooths out the noise.

```text
Trend = average of the last 6 yearly changes
```

### Step 3: Momentum

Compare the latest number with its trend.

```text
Momentum = yearly change - trend
```

- Above 0 means **speeding up**.
- 0 or below means **slowing down**.

*Example: inflation is 3.0% and its trend is 3.4%. Momentum is -0.4, so inflation is slowing down. Prices are still rising, just not as fast.*

### Step 4: Wait for two months in a row

One odd month should not change the whole picture. A new regime only counts once it shows up **two months in a row**. Until then, the model keeps the old one.

| Month | What the data says | Regime used |
| :--- | :--- | :--- |
| January | Goldilocks | Goldilocks |
| February | Reflation | Goldilocks (waiting) |
| March | Reflation | **Reflation** (confirmed) |

### Keeping the test fair

Growth and inflation numbers come out a few weeks after the month ends. The model therefore uses them **one month late**, so it never acts on a number before it was published. If a number is never published, the model uses the last one available.

---

## The Portfolio

Most of the money stays in a steady mix of 60% stocks and 40% bonds. Only a small part moves with the regime.

```text
Portfolio = 80% in the 60/40 mix + 20% in the regime's investment
```

| Regime | Stocks | Bonds | Gold | Commodities |
| :--- | ---: | ---: | ---: | ---: |
| Goldilocks | 68% | 32% | - | - |
| Reflation | 48% | 32% | - | 20% |
| Stagflation | 48% | 32% | 20% | - |
| Slowdown | 48% | 52% | - | - |

The portfolio is reset to these weights every month.

---

## Results

*Coming soon. The numbers will come straight from the finished code.*

The portfolio will be compared with two simple alternatives:

- a plain 60% stocks and 40% bonds mix
- the S&P 500 on its own

**Yearly growth** is the steady yearly rate that gets you from the start value to the end value.

```text
Yearly growth (%) = ((end value / start value) ^ (1 / years) - 1) x 100
```

*Example: $100 becomes $200 in 10 years. That is about 7.2% a year.*

**Worst drop** is the biggest fall from a previous high.

```text
Drop (%) = (value today / highest value so far - 1) x 100
Worst drop = the lowest of these numbers
```

*Example: a portfolio reaches $120, then falls to $90. That is a drop of 25%.*

---

## Dashboard

*Coming soon. One page showing the current regime, a map of the four regimes, the history, and how $100 would have grown.*

---

## How to Run It

*Coming soon. It will need Python and a free [FRED API key](https://fred.stlouisfed.org/docs/api/api_key.html).*

---

## Limits

- **The past is not the future.** A good result in this test does not mean it will work from here.
- **Short history.** The test covers about 20 years, so luck can play a big part.
- **Revised data.** Growth and inflation numbers are often corrected later. The test uses today's corrected versions, which people did not have at the time.
- **No costs.** Trading fees and taxes are not included, so real results would be lower.
- **Part of the economy.** The growth number covers factories, mines and utilities, but not services.
- **US only.**

---

## References

The ideas behind this project come from:

1. **Greetham, T. & Hartnett, M. (2004). *The Investment Clock*. Merrill Lynch.** Splits the economy into four phases using growth and inflation, and matches each one with a type of investment. It uses cash in stagflation, while this project uses gold.
2. **Bridgewater Associates. [*The All Weather Story*](https://www.bridgewater.com/research-and-insights/the-all-weather-story).** Explains how rising and falling growth and inflation affect different investments.
3. **Faber, M. (2007). [*A Quantitative Approach to Tactical Asset Allocation*](https://ssrn.com/abstract=962461). The Journal of Wealth Management.** Uses a moving average to spot trends in prices. This project uses the same idea on economic data.
4. **Ilmanen, A. (2011). *Expected Returns: An Investor's Guide to Harvesting Market Rewards*. Wiley.** A broad guide to what drives the returns of different investments.

---

*This is an educational project, not investment advice.*

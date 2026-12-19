# Macro Regime Tracker

The economy is always changing. Sometimes it is growing quickly, sometimes it is losing steam, and prices can rise faster or slower along the way. Different investments tend to do well at different times.

This is a simple Python project that tries to make sense of that. Every month, it asks two questions about the US economy:

1. Is **growth** speeding up or slowing down?
2. Is **inflation** speeding up or slowing down?

The answers place the economy in one of four "regimes", which is just another word for the type of environment we are in. Each regime is matched with one type of investment, and the project tests what would have happened if a portfolio had leaned towards that investment.

**The goal is to understand the economy better, not to beat the market.**

**[Open the dashboard](https://pvvdrv.github.io/Macro-regime-tracker/)** to see where the economy is now.

---

## The Four Regimes

Growth can be speeding up or slowing down, and so can inflation. Put the two together and there are four possible combinations. Each one has a name, and an investment that would be expected to do well in it.

| Regime | Growth | Inflation | Leans towards | Why |
| :--- | :---: | :---: | :--- | :--- |
| **Goldilocks** | Speeding up | Slowing down | Stocks | Companies are growing and prices are under control. |
| **Reflation** | Speeding up | Speeding up | Commodities | Strong demand tends to push up the price of oil, metals and food. |
| **Stagflation** | Slowing down | Speeding up | Gold | Companies are squeezed, and many people use gold to protect their money. |
| **Slowdown** | Slowing down | Slowing down | Bonds | Interest rates often fall, which lifts the price of existing bonds. |

These are common patterns, not guarantees. Markets can move for many other reasons, so part of this project is checking how often these patterns really held up.

---

## The Data

The project needs two kinds of data: numbers that describe the economy, and prices for the four investments. All of it is free and updated regularly.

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

The model does not try to predict the future. It looks at the latest numbers, compares them with the recent past, and follows the same four steps every month. Growth and inflation both go through steps 1 to 3 separately. Step 4 then uses the two answers together.

### Step 1: Yearly change

A single month does not say much on its own, so we compare it with the same month last year. Looking over a full year gives a steadier picture than looking at one month at a time.

$$
\text{Yearly change} = \left( \frac{\text{This month}}{\text{Same month last year}} - 1 \right) \times 100
$$

*Example: a price index goes from 100 to 103 in a year. The yearly change is 3%.*

### Step 2: Trend

Monthly numbers jump around, so we also need to know what has been normal lately. To find that, we take the average of the last 6 yearly changes, including this month's.

$$
\text{Trend} = \frac{\text{Sum of the last 6 yearly changes}}{6}
$$

### Step 3: Momentum

Now we compare the latest yearly change with its trend. This tells us the direction things are moving in, which matters more here than how high or low the number is.

$$
\text{Momentum} = \text{Yearly change} - \text{Trend}
$$

- Above 0 means **speeding up**.
- 0 or below means **slowing down**.

*Example: inflation is 3.0% and its trend is 3.4%. Momentum is -0.4, so inflation is slowing down. Prices are still rising, just not as fast.*

### Step 4: Wait for two months in a row

One odd month should not change the whole picture, and switching back and forth too often is not useful. So a new regime only counts once it shows up **two months in a row**. Until then, the model keeps the old one.

| Month | What the data says | Regime used |
| :--- | :--- | :--- |
| January | Goldilocks | Goldilocks |
| February | Reflation | Goldilocks (waiting) |
| March | Reflation | **Reflation** (confirmed) |

### Keeping the test fair

When testing an idea on the past, it is easy to cheat by accident and use information nobody had yet. Growth and inflation numbers, for example, come out a few weeks after the month ends. The model therefore uses them **one month late**, so it does not act on a number before it was published. The only exception is late 2025, when a US government shutdown delayed two of the growth reports for longer than that.

The same shutdown meant the October 2025 inflation number was never published. When a number is missing, the model reuses the last yearly change it could work out.

---

## The Portfolio

Putting all the money into one investment is risky, because the model will sometimes be wrong. Instead, most of the money stays in a steady mix of 60% stocks and 40% bonds, and only a small part moves with the regime.

$$
\text{Portfolio} = 0.8 \times \text{60/40 mix} + 0.2 \times \text{Regime investment}
$$

That works out to the following:

| Regime | Stocks | Bonds | Gold | Commodities |
| :--- | ---: | ---: | ---: | ---: |
| Goldilocks | 68% | 32% | - | - |
| Reflation | 48% | 32% | - | 20% |
| Stagflation | 48% | 32% | 20% | - |
| Slowdown | 48% | 52% | - | - |

Prices move during the month, so the portfolio is set back to these weights every month.

---

## Results

A result only means something next to an alternative. The portfolio is compared with two simple ones that anyone could follow without a model:

- a plain 60% stocks and 40% bonds mix
- the S&P 500 on its own

Two numbers are used to compare them: one for how much the money grew, and one for how bad the worst moment was.

**Yearly growth** is the steady yearly rate that gets you from the start value to the end value.

$$
\text{Yearly growth} = \left[ \left( \frac{\text{End value}}{\text{Start value}} \right)^{\frac{1}{\text{Years}}} - 1 \right] \times 100
$$

*Example: $100 becomes $200 in 10 years. That is about 7.2% a year.*

**Worst drop** is the biggest fall from a previous high. It shows how painful the hardest period would have been. We work out the drop for every month, and the worst drop is the largest one.

$$
\text{Drop} = \left( \frac{\text{Value now}}{\text{Highest value so far}} - 1 \right) \times 100
$$

*Example: a portfolio reaches $120, then falls to $90. That is a drop of 25%.*

### How it did

This is what would have happened to $100 from the end of February 2006 to the end of November 2026.

| | Yearly growth | Worst drop | $100 became |
| :--- | ---: | ---: | ---: |
| **Regime portfolio** | 8.0% | -26.9% | $491 |
| 60/40 mix | 8.0% | -28.5% | $499 |
| S&P 500 | 10.8% | -50.8% | $834 |

**Following the regimes did not beat a plain 60/40 mix.** The growth was almost the same, and the worst drop was only slightly smaller. The S&P 500 grew the most, but at one point it lost about half its value.

### Did the patterns hold up?

This table shows the average monthly return of each investment in each regime. The one the model leans towards is in bold.

| Regime | Months | Stocks | Bonds | Gold | Commodities |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Goldilocks | 48 | **1.77%** | 0.77% | 1.55% | 0.60% |
| Reflation | 59 | 1.14% | -0.07% | 0.97% | **1.14%** |
| Stagflation | 60 | -0.06% | 1.02% | **0.47%** | -0.93% |
| Slowdown | 82 | 1.08% | **-0.23%** | 0.61% | 0.54% |

- **Goldilocks** worked as expected, with stocks doing best.
- **Reflation** was good for commodities, but stocks did just as well.
- **Stagflation** was bad for stocks, as expected. Gold did better than stocks, but bonds did better than gold.
- **Slowdown** did not work. Bonds were expected to do best, and they did worst.

So the regimes do say something about how investments behave, but not enough to rely on them for investing.

---

## Dashboard

The [dashboard](https://pvvdrv.github.io/Macro-regime-tracker/) puts everything on one page:

- **Where we are now:** the current regime, and what changed since last month.
- **The map:** the last six months, placed on the four regimes.
- **The calendar:** the regime for every month since 2006.
- **What $100 would have become:** the regime portfolio next to the two alternatives.
- **What we found:** the main lessons, and how the project can help.

It is updated by hand, so it shows the month it was last run. The results above are from November 2026, so the dashboard may show newer numbers.

---

## How to Run It

You need Python 3.11 or newer, and a free [FRED API key](https://fred.stlouisfed.org/docs/api/api_key.html).

**1. Download the project and install what it needs**

```bash
git clone https://github.com/pvvdrv/Macro-regime-tracker.git
cd Macro-regime-tracker
pip install -r requirements.txt
```

**2. Save your FRED key**

On Windows, run this and then open a new terminal:

```powershell
setx FRED_API_KEY "your-key-here"
```

On Mac or Linux, run this in the terminal you are using:

```bash
export FRED_API_KEY="your-key-here"
```

Keep the key private, and never put it in the code.

**3. Run it**

```bash
python dashboard.py
```

This gets the latest data and saves the page as `docs/index.html`, which you can open in a browser. Each step can also be run on its own:

| File | What it does |
| :--- | :--- |
| `get_data.py` | Downloads the data and lists anything missing |
| `find_regime.py` | Works out the regime for each month |
| `portfolio.py` | Tests the portfolio and prints the results |
| `dashboard.py` | Builds the dashboard, using the layout in `template.html` |
| `test_tracker.py` | Checks that the rules work, by running `pytest` |

**Updating it each month**

The dashboard now updates itself. A GitHub Action (`.github/workflows/update-dashboard.yml`) runs every morning, rebuilds the page and saves it only if there are new numbers, which usually happens once a month after the new data are published. It can also be run by hand from the **Actions** tab.

It needs the FRED key saved as a repository secret called `FRED_API_KEY` (**Settings → Secrets and variables → Actions → New repository secret**).

To update by hand instead, run `python dashboard.py` and push the new page:

```bash
git add docs/index.html
git commit -m "Update dashboard"
git push
```

---

## Limits

This is a simple model of a complicated world, so it is worth being clear about what it cannot do.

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

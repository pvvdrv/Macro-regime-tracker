# Import packages
from calendar import month_abbr
from pathlib import Path
from string import Template

import plotly.graph_objects as go

from find_regime import find_regimes
from get_data import get_economy, get_prices
from portfolio import REGIME_INVESTMENTS, compare, get_results, get_values, line_up, regime_returns

# File locations
TEMPLATE = Path("template.html")
PAGE = Path("docs/index.html")

# Page settings
FIRST_MONTH = "2006-02"
MAP_MONTHS = 6

# Naming colours
REGIME_COLOURS = {
    "Goldilocks": "#2fa36b",
    "Reflation": "#e8a317",
    "Stagflation": "#a8322a",
    "Slowdown": "#2f5fb3",
}
LINE_STYLES = {
    "Regime portfolio": {"color": "#111111", "width": 2.5},
    "60/40 mix": {"color": "#8a4fb5", "width": 2},
    "S&P 500": {"color": "#8c8c8c", "width": 2},
}

# Explaining regimes
MEANINGS = {
    "Goldilocks": "growth is speeding up while inflation slows down",
    "Reflation": "growth and inflation are both speeding up",
    "Stagflation": "growth is slowing down while inflation speeds up",
    "Slowdown": "growth and inflation are both slowing down",
}


# Month names
def long_month(month):
    return month.strftime("%B %Y")


# Speeding up or slowing down
def direction(momentum):
    return "Speeding up" if momentum > 0 else "Slowing down"


# What changed
def describe_change(table):
    regime, signal = table["Regime"].iloc[-1], table["Signal"].iloc[-1]
    previous = table["Regime"].iloc[-2]

    if regime != previous:
        return f"This is a change from last month, when it was in {previous}."

    started = table.index[table["Regime"] != table["Regime"].shift()][-1]
    text = f"This has not changed since last month. It has been in {regime} since {long_month(started)}."
    if signal != regime:
        text += f" The newest numbers point to {signal}, but that needs one more month to count."
    return text


# Table rows
def table_row(cells, tag="td", numbers=False):
    style = ' class="number"' if numbers else ""
    first, *rest = cells
    return f"<tr><{tag}>{first}</{tag}>" + "".join(f"<{tag}{style}>{cell}</{tag}>" for cell in rest) + "</tr>"


# This month's table
def make_now_table(table):
    now, before = table.iloc[-1], table.iloc[-2]
    rows = [table_row(["", "This month", "Last month"], "th")]
    for name in ["Growth", "Inflation"]:
        rows.append(table_row([name, direction(now[name]), direction(before[name])]))
    rows.append(table_row(["Regime", now["Regime"], before["Regime"]]))
    rows.append(table_row(["Portfolio leans towards", REGIME_INVESTMENTS[now["Regime"]],
                           REGIME_INVESTMENTS[before["Regime"]]]))
    return f"<table>{''.join(rows)}</table>"


# Results table
def make_results_table(results):
    rows = [table_row(["", "Yearly growth", "Worst drop", "$100 became"], "th", True)]
    for name, row in results.iterrows():
        rows.append(table_row([name.replace("&", "&amp;"), f"{row['Yearly growth %']:.1f}%",
                               f"{row['Worst drop %']:.1f}%", f"${row['$100 became']:,.0f}"], numbers=True))
    return f"<table>{''.join(rows)}</table>"


# Compare with 60/40
def describe_results(results):
    gap = results.loc["Regime portfolio", "Yearly growth %"] - results.loc["60/40 mix", "Yearly growth %"]
    if abs(gap) < 0.25:
        return "Following the regimes did about as well as the plain 60/40 mix. It did not beat it."
    word = "better" if gap > 0 else "worse"
    return f"Following the regimes did {word} than the plain 60/40 mix, by {abs(gap):.1f}% a year."


# Plain chart style
def style_chart(chart, height, **layout):
    chart.update_layout(
        height=height, margin={"l": 8, "r": 8, "t": 8, "b": 8},
        paper_bgcolor="white", plot_bgcolor="white",
        font={"family": "Arial, Helvetica, sans-serif", "size": 13, "color": "#333"},
        hoverlabel={"bgcolor": "white", "font": {"color": "#111"}}, **layout)
    chart.update_xaxes(fixedrange=True, automargin=True)
    chart.update_yaxes(fixedrange=True, automargin=True)


# Chart to HTML
def chart_html(chart, name, first=False):
    return chart.to_html(full_html=False, include_plotlyjs="cdn" if first else False,
                         div_id=name, config={"displayModeBar": False, "responsive": True})


# Four-box map
def make_map(table):
    recent = table.tail(MAP_MONTHS)
    latest = recent["Growth"].iloc[-1]
    limit = max(0.5, recent[["Growth", "Inflation"]].abs().max().max() * 1.3)
    boxes = {"Goldilocks": (-1, 1), "Reflation": (1, 1), "Slowdown": (-1, -1), "Stagflation": (1, -1)}

    chart = go.Figure()
    for regime, (x, y) in boxes.items():
        chart.add_shape(type="rect", x0=0, x1=x * limit, y0=0, y1=y * limit, layer="below",
                        line_width=0, fillcolor=REGIME_COLOURS[regime], opacity=0.12)
        chart.add_annotation(x=x * limit * 0.96, y=y * limit * 0.96, text=f"<b>{regime}</b>", showarrow=False,
                             xanchor="right" if x > 0 else "left", yanchor="top" if y > 0 else "bottom",
                             font={"size": 15, "color": "#111"})

    chart.add_scatter(
        x=recent["Inflation"], y=recent["Growth"], mode="lines+markers+text", showlegend=False,
        line={"color": "#777", "width": 1.5},
        marker={"opacity": 1, "size": [8] * (len(recent) - 1) + [15], "color": ["#777"] * (len(recent) - 1) + ["#111"]},
        text=[month.strftime("%b") for month in recent.index],
        textposition=["top center" if growth >= latest else "bottom center" for growth in recent["Growth"]],
        hovertext=[f"{long_month(month)}<br>Growth: {direction(row['Growth']).lower()}"
                   f"<br>Inflation: {direction(row['Inflation']).lower()}" for month, row in recent.iterrows()],
        hoverinfo="text")

    style_chart(chart, 420)
    axis = {"range": [-limit, limit], "showticklabels": False, "showgrid": False,
            "zeroline": True, "zerolinecolor": "#111", "zerolinewidth": 1}
    chart.update_xaxes(title="← Inflation slowing down  |  speeding up →", **axis)
    chart.update_yaxes(title="← Growth slowing down  |  speeding up →", **axis)
    return chart


# Regime calendar
def make_calendar(regimes):
    names = list(REGIME_COLOURS)
    years = range(regimes.index[0].year, regimes.index[-1].year + 1)
    months = list(month_abbr)[1:]

    # One box per month
    boxes = [[None] * 12 for _ in years]
    labels = [[""] * 12 for _ in years]
    for month, regime in regimes.items():
        row, column = month.year - years[0], month.month - 1
        boxes[row][column] = names.index(regime)
        labels[row][column] = f"{long_month(month)}: {regime}"

    # One colour per regime
    colours = []
    for number, name in enumerate(names):
        colours += [[number / 4, REGIME_COLOURS[name]], [(number + 1) / 4, REGIME_COLOURS[name]]]

    chart = go.Figure(go.Heatmap(
        x=months, y=[str(year) for year in years], z=boxes, text=labels, hoverinfo="text",
        colorscale=colours, zmin=-0.5, zmax=3.5, showscale=False, xgap=2, ygap=2, hoverongaps=False))
    style_chart(chart, 24 * len(years) + 40)
    chart.update_xaxes(side="top", showgrid=False, tickangle=0)
    chart.update_yaxes(type="category", autorange="reversed", showgrid=False, dtick=1)
    return chart


# Calendar colour guide
def make_guide(regimes):
    share = regimes.value_counts(normalize=True) * 100
    return "<ul class=\"guide\">" + "".join(
        f'<li><span style="background: {colour}"></span>{name}, {share.get(name, 0):.0f}% of months</li>'
        for name, colour in REGIME_COLOURS.items()) + "</ul>"


# Growth of $100
def make_growth(values):
    chart = go.Figure()
    for name in ["S&P 500", "60/40 mix", "Regime portfolio"]:
        chart.add_scatter(x=values.index.to_timestamp(how="end").normalize(), y=values[name], name=name.replace("&", "&amp;"),
                          mode="lines", line=LINE_STYLES[name], hovertemplate="$%{y:,.0f}")

    style_chart(chart, 380, hovermode="x unified",
                legend={"orientation": "h", "x": 0, "y": 1.02, "yanchor": "bottom", "traceorder": "reversed"})
    chart.update_xaxes(showgrid=False, linecolor="#111", hoverformat="%B %Y")
    chart.update_yaxes(tickprefix="$", gridcolor="#e5e5e5", rangemode="tozero")
    return chart


# Join names
def join_names(names):
    return " and ".join([", ".join(names[:-1]), names[-1]]) if len(names) > 1 else "".join(names)


# What we found
def describe_findings(regimes, results, returns):
    switches = (regimes != regimes.shift()).sum() - 1
    length = len(regimes) / (switches + 1)

    stocks = returns["Stocks"]
    best, worst = stocks.idxmax(), stocks.idxmin()

    # Within 0.05% counts as a tie
    investments = returns.drop(columns="Months")
    worked = [regime for regime, name in REGIME_INVESTMENTS.items()
              if investments.loc[regime, name] >= investments.loc[regime].max() - 0.05]
    failed = [regime for regime in REGIME_INVESTMENTS if regime not in worked]

    patterns = []
    if worked:
        patterns.append(f"The investment we expected to do best did so, or tied for best, in {join_names(worked)}.")
    if failed:
        patterns.append(f"It did not in {join_names(failed)}.")

    drops = results["Worst drop %"]
    findings = [
        ("The economy changes direction often.",
         f"The regime has changed {switches} times since {regimes.index[0].year}, "
         f"and each one lasts about {length:.0f} months on average."),
        ("Stocks behave differently in each regime.",
         f"They did best in {best}, with an average return of {stocks[best]:.1f}% a month, "
         f"and worst in {worst}, with {stocks[worst]:.1f}%."),
        ("The common patterns only held up some of the time.", " ".join(patterns)),
        ("Knowing the regime is not the same as making more money.",
         f"{describe_results(results)} The regime portfolio's worst drop was {abs(drops['Regime portfolio']):.1f}%, "
         f"compared with {abs(drops['60/40 mix']):.1f}% for the 60/40 mix."),
    ]
    return "<ul>" + "".join(f"<li><strong>{title}</strong> {text}</li>" for title, text in findings) + "</ul>"


# Build the page
def build_page(table, prices):
    matched, returns = line_up(table["Regime"], prices)
    values = get_values(get_results(matched, returns))
    results = compare(values)
    regimes = table["Regime"].loc[FIRST_MONTH:]
    month = table.index[-1]

    return Template(TEMPLATE.read_text(encoding="utf-8")).substitute(
        month=long_month(month),
        data_month=long_month(month - 1),
        regime=table["Regime"].iloc[-1],
        meaning=MEANINGS[table["Regime"].iloc[-1]],
        change=describe_change(table),
        now_table=make_now_table(table),
        map_chart=chart_html(make_map(table), "map", first=True),
        guide=make_guide(regimes),
        calendar_chart=chart_html(make_calendar(regimes), "calendar"),
        growth_chart=chart_html(make_growth(values), "growth"),
        results_table=make_results_table(results),
        findings=describe_findings(regimes, results, regime_returns(matched, returns)),
        period=f"From the end of {long_month(values.index[0])} to the end of {long_month(values.index[-1])}",
    )


# Save the page
if __name__ == "__main__":
    page = build_page(find_regimes(get_economy()), get_prices())
    PAGE.parent.mkdir(exist_ok=True)
    PAGE.write_text(page, encoding="utf-8")
    print(f"Saved {PAGE}")

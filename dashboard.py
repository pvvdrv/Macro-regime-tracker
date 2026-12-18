# Import packages
from portfolio import REGIME_INVESTMENTS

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

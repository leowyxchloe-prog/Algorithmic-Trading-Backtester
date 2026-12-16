import pandas as pd
import plotly.graph_objects as go
from backtester import backtester
from metrics import drawdown, sharpe_ratio
from strategies import moving_average, trading_signals


def price_chart(results):
    # +1 on the day the signal turns on (buy), -1 on the day it turns off (sell)
    change = results["Signal"].diff().fillna(results["Signal"])
    buys = results[change == 1]
    sells = results[change == -1]

    fig = go.Figure()
    fig.add_scatter(x=results.index, y=results["Close"], name="Close",
                    mode="lines", line=dict(color="#8a8a8a", width=2))
    fig.add_scatter(x=buys.index, y=buys["Close"], name="Buy", mode="markers",
                    marker=dict(symbol="triangle-up", size=12, color="#257de0"))
    fig.add_scatter(x=sells.index, y=sells["Close"], name="Sell", mode="markers",
                    marker=dict(symbol="triangle-down", size=12, color="#f47230"))
    fig.update_layout(title="Price and trades", yaxis_title="Price")
    return fig


def drawdown_chart(results):
    fig = go.Figure()
    fig.add_scatter(x=results.index, y=drawdown(results["Strategy Cumulative"]),
                    name="Strategy", line=dict(color="#257de0", width=2))
    fig.add_scatter(x=results.index, y=drawdown(results["Buy and Hold Cumulative"]),
                    name="Buy and hold", line=dict(color="#f47230", width=2))
    fig.update_layout(title="Drawdown from peak", yaxis_tickformat=".0%",
                      hovermode="x unified")
    return fig


def sharpe_grid(data, risk_free_rate, shorts, longs):
    # Score every pair on the same days, after the longest average has warmed up
    warmup = max(longs)
    grid = pd.DataFrame(index=shorts, columns=longs, dtype=float)
    for s in shorts:
        for l in longs:
            if s < l:
                results = backtester(trading_signals(moving_average(data, s, l)))
                returns = results["Strategy Return"].iloc[warmup:]
                grid.loc[s, l] = sharpe_ratio(returns, risk_free_rate)
    return grid


def sharpe_heatmap(grid):
    fig = go.Figure(go.Heatmap(
        z=grid.values,
        x=[str(l) for l in grid.columns],
        y=[str(s) for s in grid.index],
        colorscale=[[0, "#ec4647"], [0.5, "#efefef"], [1, "#257de0"]],
        zmid=0, xgap=2, ygap=2,
        colorbar_title="Sharpe",
        hovertemplate="Short %{y}, long %{x}<br>Sharpe %{z:.2f}<extra></extra>",
    ))
    fig.update_layout(title="Sharpe ratio by moving-average window",
                      xaxis_title="Long window (days)",
                      yaxis_title="Short window (days)")
    fig.update_xaxes(type="category")
    fig.update_yaxes(type="category")
    return fig
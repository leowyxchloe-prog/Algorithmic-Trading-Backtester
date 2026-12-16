import pandas as pd

def total_return(returns):
    return (1+returns).prod()-1

def annual_volatility(returns):
    return returns.std() * (252 ** 0.5)

def drawdown(cumulative_returns):
    peak = cumulative_returns.cummax()
    return cumulative_returns / peak - 1

def max_drawdown(cumulative_returns):
    return drawdown(cumulative_returns).min()

def sharpe_ratio(returns, risk_free_rate):
    excess = returns - risk_free_rate / 252
    return excess.mean() / excess.std() * 252 ** 0.5

def get_closed_pirce(ticker):
    return ticker["Close"]



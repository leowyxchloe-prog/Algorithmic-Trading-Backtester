import pandas as pd

def total_return(returns):
    return (1+returns).prod()-1

def annual_volatility(returns):
    return returns.sd() * (252 ** 0.5)

def max_drawdown(cumulative_returns):
    cum_max = cumulative_returns.cummax()
    running_drawdown = (cumulative_returns - cum_max) / cum_max
    return running_drawdown.min()

def sharpe_ratio(returns, risk_free_rate):
    annual_return = returns * 252
    return (annual_return - risk_free_rate) / returns.sd() * (252 ** 0.5)

def get_closed_pirce(ticker):
    return ticker["Close"]



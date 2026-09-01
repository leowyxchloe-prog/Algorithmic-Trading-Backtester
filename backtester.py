import pandas as pd

def backtester(data):
    data = data.copy()
    data["Position"] = data["Signal"].shift(1)
    data["Market Return"] = data["Close"].pct_change()
    data["Strategy Return"] = data["Position"] * data["Market Return"]
    data["Strategy Cumulative"] = (1 + data["Strategy Return"]).cumprod()
    data["Buy and Hold Cumulative"] = (1 + data["Market Return"]).cumprod()
    return data


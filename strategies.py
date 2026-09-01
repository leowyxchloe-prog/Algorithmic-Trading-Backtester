import pandas as pd
from data import * 
import numpy as np

def moving_average(data, short_term, long_term):

    data = data.copy()

    data["Short_MA"] = (
        data["Close"]
        .rolling(window=short_term)
        .mean()
    )

    data["Long_MA"] = (
        data["Close"]
        .rolling(window=long_term)
        .mean()
    )

    return data


def trading_signals(data):

    data = data.copy()

    data["Signal"] = (
        data["Short_MA"] > data["Long_MA"]
    ).astype(int)

    return data

def relative_strength_index(data, period):
    data = data.copy()
    delta = data["Close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    average_gain = gain.rolling(window=period).mean()
    average_loss = loss.rolling(window=period).mean()

    rs = average_gain / average_loss

    data["RSI"] = 100 - (100 / (1 + rs))

    return data

def rsi_trading_signal(data, oversold = 30, overbought = 70):
    data["Signal"] = np.nan
    data.loc[data["RSI"] < oversold, "Signal"] = 1
    data.loc[data["RSI"] > overbought, "Signal"] = 0
    data["Signal"] = data["Signal"].ffill()

    return data

def macd(data, fast_period = 12, slow_period = 26, signal_period =9):
    data = data.copy()
    data["Fast_EMA"] = data["Close"].ewm(span = fast_period, adjust = False).mean()
    data["Slow_EMA"] = data["Close"].ewm(span = slow_period, adjust = False).mean()
    data["MACD"] = data["Fast_EMA"] - data["Slow_EMA"]
    data["MACD_Signal"] = data["MACD"].ewm(span = signal_period, adjust = False).mean()
    return data

def macd_trading_signal(data):
    data["Signal"] = 0
    data["Signal"] = data.loc[data["MACD"]> data["MACD_Signal"], "Signal"] = 1
    return data
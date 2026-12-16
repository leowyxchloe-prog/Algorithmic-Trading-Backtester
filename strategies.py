import pandas as pd
from data import * 
import numpy as np

def moving_average(data, short_term, long_term):
    data = data.copy()
    data["Short_MA"] = (data["Close"].rolling(window=short_term).mean())
    data["Long_MA"] = (data["Close"].rolling(window=long_term).mean())
    return data


def trading_signals(data):
    data = data.copy()
    data["Signal"] = (data["Short_MA"] > data["Long_MA"]).astype(int)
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
    data = data.copy()
    data["Signal"] = 0
    data["Signal"] = (data['MACD'] >  data['MACD_Signal']).astype(int)
    return data

def hold_between(entry, exit):
    signal = pd.Series(np.nan, index=entry.index)
    signal[entry] = 1
    signal[exit] = 0
    return signal.ffill().fillna(0).astype(int)

def macd_rsi_trading_signal(data, oversold=30, lookback=10):
    data = data.copy()
    uptrend = data["MACD"] > data["MACD_Signal"]
    recent_dip = data["RSI"].rolling(lookback).min() < oversold
    data["Signal"] = hold_between(entry=uptrend & recent_dip, exit=~uptrend)
    return data

def bollinger_trading_signal(data, window=20, num_std=2.0):
    data = data.copy()
    data["Middle"] = data["Close"].rolling(window).mean()
    band = num_std * data["Close"].rolling(window).std()
    data["Upper"] = data["Middle"] + band
    data["Lower"] = data["Middle"] - band
    data["Signal"] = hold_between(entry=data["Close"] < data["Lower"],
                                  exit=data["Close"] > data["Middle"])
    return data

def breakout_trading_signal(data, entry_window=50, exit_window=20):
    data = data.copy()
    previous_high = data["Close"].rolling(entry_window).max().shift(1)
    previous_low = data["Close"].rolling(exit_window).min().shift(1)
    data["Signal"] = hold_between(entry=data["Close"] > previous_high,
                                  exit=data["Close"] < previous_low)
    return data

def macd_trend_trading_signal(data, trend_period=200):
    data = data.copy()
    data["Trend_EMA"] = data["Close"].ewm(span=trend_period, adjust=False).mean()
    data["Signal"] = ((data["MACD"] > data["MACD_Signal"])
                      & (data["Close"] > data["Trend_EMA"])).astype(int)
    data.iloc[:trend_period, data.columns.get_loc("Signal")] = 0  
    return data
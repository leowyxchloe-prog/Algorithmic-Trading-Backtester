import yfinance as yf
import pandas as pd

def download_data(ticker, start, end):
    data = yf.download(
        ticker, 
        start = start,
        end = end,
        auto_adjust = True,
        multi_level_index=False
    ) 
    
    print("BEFORE:", data.columns)

    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    print("AFTER:", data.columns)

    return data

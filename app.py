import streamlit as st
from strategies import *
from backtester import *
from metrics import *
from data import *

st.title("Algorithmic Trading Backtester")

ticker = st.text_input("Enter a Stock:", value = "D05.SI" )
start = st.date_input("start_date", value = pd.to_datetime("2023-01-01"))
end = st.date_input("end_date", value = pd.to_datetime("2025-12-31"))
risk_free_rate = st.number_input("Risk_Free Rate", min_value= 0.0, max_value=0.2, value = 0.04, step = 0.005)

strategy = st.selectbox("Select a Strategy:", ['Simple Moving Average', "RSI", "MACD"])
if strategy == "Simple Moving Average":
    short_term = st.number_input(
        "Short Moving Average",
        min_value=1,
        max_value=200,
        value=20
    )
    long_term = st.number_input(
        "Long Moving Average",
        min_value=2,
        max_value=300,
        value=50
    )

elif strategy == "RSI":
     period = st.number_input("RSI Period", min_value =1, max_value= 50, value = 14)

elif strategy == "MACD":
     fast_period = st.number_input("Fast Period", min_value =1, max_value= 50, value = 12)
     short_period = st.number_input("Slow Period", min_value =1, max_value= 50, value = 26)
     signal_period = st.number_input("RSI Period", min_value =1, max_value= 50, value = 9)

if st.button("Run Backtest"):
        ticker = ticker.strip().upper() ## what does this do 
        if ticker ==  "":
            st.error("Please enter a ticker")
        elif strategy =="Simple Moving Average":
            data = download_data(ticker, start, end)
            data = moving_average(data,short_term, long_term)
            data = trading_signals(data)


        elif strategy == "RSI":
            data = download_data(ticker, start, end)
            data = relative_strength_index(data,period)
            data = rsi_trading_signal(data)

        elif strategy == "MACD":
             data = download_data(ticker, start, end)
             data = macd(data,fast_period, short_period, signal_period)
             data = macd_trading_signal(data)

        results = backtester(data)
            
        st.subheader("Backtest Performance")

        st.metric("Strategy Total Return", 
                f"{(results['Strategy Cumulative']).iloc[-1]-1:.2%}")
        st.metric(" Buy and Hold Return", 
                f"{(results['Buy and Hold Cumulative']).iloc[-1]-1:.2%}")

        st.line_chart(
            results[
                ["Strategy Cumulative", "Buy and Hold Cumulative"]
            ])

        if strategy == "RSI":
            st.line_chart(data.set_index(data.index)[["RSI"]])

        elif strategy == "MACD":
             st.subheader("MACD vs. Signal Line")
             st.line_chart(data[["MACD", "MACD_Signal"]])
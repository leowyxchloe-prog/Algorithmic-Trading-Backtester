import streamlit as st
from strategies import *
from backtester import *
from metrics import *
from data import *
from charts import * 

st.title("Algorithmic Trading Backtester")

ticker = st.text_input("Enter a Stock:", value = "D05.SI" )
start = st.date_input("start_date", value = pd.to_datetime("2023-01-01"))
end = st.date_input("end_date", value = pd.to_datetime("2025-12-31"))
risk_free_rate = st.number_input("Risk_Free Rate", min_value= 0.0, max_value=0.2, value = 0.04, step = 0.005)

strategy = st.selectbox("Select a Strategy:", ['Simple Moving Average', "RSI", "MACD", "MACD + RSI",  
                                               "MACD + EMA Trend", "Bollinger Bands", "Breakout"])
if strategy == "Simple Moving Average":
    short_term = st.number_input("Short Moving Average",min_value=1,max_value=200,value=20)
    long_term = st.number_input("Long Moving Average",min_value=2,max_value=300, value=50)

elif strategy == "RSI":
     period = st.number_input("RSI Period", min_value =1, max_value= 50, value = 14)

elif strategy == "MACD":
     fast_period = st.number_input("Fast Period", min_value =1, max_value= 50, value = 12)
     short_period = st.number_input("Slow Period", min_value =1, max_value= 50, value = 26)
     signal_period = st.number_input("RSI Period", min_value =1, max_value= 50, value = 9)

elif strategy == "MACD + RSI":
    oversold = st.number_input("RSI oversold level", min_value=10, max_value=50, value=30)
    lookback = st.number_input("Days the RSI dip stays valid", min_value=1, max_value=50, value=10)

elif strategy == "MACD + EMA Trend":
    trend_period = st.number_input("Trend EMA (days)", min_value=50, max_value=300, value=200)

elif strategy == "Bollinger Bands":
    window = st.number_input("Window", min_value=5, max_value=100, value=20)
    num_std = st.number_input("Band width (standard deviations)", min_value=0.5, max_value=4.0, value=2.0, step=0.5)

elif strategy == "Breakout":
    entry_window = st.number_input("Buy at a new high of (days)", min_value=5, max_value=250, value=50)
    exit_window = st.number_input("Sell at a new low of (days)", min_value=5, max_value=250, value=20)

if st.button("Run Backtest"):
        ticker = ticker.strip().upper() 
        if ticker ==  "":
            st.error("Please enter a ticker")
            st.stop()

        elif strategy == "Simple Moving Average":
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

        elif strategy == "MACD + RSI":
            data = download_data(ticker, start, end)
            data = macd(data)
            data = relative_strength_index(data, 14)
            data = macd_rsi_trading_signal(data, oversold, lookback)

        elif strategy == "MACD + EMA Trend":
            data = download_data(ticker, start, end)
            if 0 < len(data) <= trend_period:
                st.error(f"This needs more than {trend_period} trading days. Choose an earlier start date.")
                st.stop()
            data = macd(data)
            data = macd_trend_trading_signal(data, trend_period)


        elif strategy == "Bollinger Bands":
            data = download_data(ticker, start, end)
            data = bollinger_trading_signal(data, window, num_std)

        elif strategy == "Breakout":
            data = download_data(ticker, start, end)
            data = breakout_trading_signal(data, entry_window, exit_window)

        if data.empty:
             st.error("No data found. Check the ticker and dates")
             st.stop()

        results = backtester(data)
            
        st.subheader("Backtest Performance")

        def show_metrics(label, returns, cumulative):
            st.markdown(f"**{label}**")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total return", f"{total_return(returns):.1%}")
            c2.metric("Sharpe", f"{sharpe_ratio(returns, risk_free_rate):.2f}")
            c3.metric("Volatility", f"{annual_volatility(returns):.1%}")
            c4.metric("Max drawdown", f"{max_drawdown(cumulative):.1%}")

        show_metrics("Strategy", results["Strategy Return"], results["Strategy Cumulative"])
        show_metrics("Buy and hold", results["Market Return"], results["Buy and Hold Cumulative"])

        trades = int(results["Position"].diff().abs().sum())
        st.caption(f"{trades} trades (buys + sells), "
                   f"invested {results['Position'].mean():.0%} of the time")

             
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

             st.plotly_chart(price_chart(results))
             st.plotly_chart(drawdown_chart(results))

        if strategy == "Simple Moving Average": 
            longs = range(40, 201, 20)
            if len(data) < max(longs) + 100:
                st.info("Choose a longer date range to see the heatmap.")
            else:
                grid = sharpe_grid(data, risk_free_rate, range(5, 51, 5), longs)
                st.plotly_chart(sharpe_heatmap(grid))

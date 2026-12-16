# Algorithmic Trading Backtester

A Streamlit app that tests trading strategies on historical stock prices and compares them with simply buying and holding the stock.

Enter a ticker, choose a date range and a strategy, and the app shows how it would have performed after trading costs.

## Features

- Seven strategies with adjustable settings
- Total return, Sharpe ratio, volatility and maximum drawdown, shown next to buy and hold
- A cost of 0.1% on every buy and sell
- Price chart with buy and sell markers, and a drawdown chart
- Heatmap of Sharpe ratios across moving-average windows, to show whether a result depends on one lucky setting


## Run it

### With Docker

```bash
git clone https://github.com/leowyxchloe-prog/Algorithmic-Trading-Backtester.git
cd Algorithmic-Trading-Backtester
docker compose up --build
```

Open http://localhost:8501. Press `Ctrl+C` to stop.

### With Python

Run these from the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

An internet connection is needed, as prices are downloaded from Yahoo Finance. Use Yahoo's ticker format, for example `D05.SI` for DBS or `AAPL` for Apple.

## How it works

1. `data.py` downloads daily prices, adjusted for splits and dividends.
2. `strategies.py` calculates the indicators and a `Signal` column: 1 for invested, 0 for cash.
3. `backtester.py` moves the signal forward by one day, so each day's return only uses information from earlier days. It then subtracts trading costs.
4. `metrics.py` calculates the performance figures.
5. `charts.py` draws the charts and runs the heatmap.
6. `app.py` is the Streamlit interface.

## Limitations

- **Trade prices are idealised.** A signal uses the day's closing price, and the trade is assumed to happen at that same close. Real orders would fill at a slightly different price.
- **Costs are simplified.** Every trade costs a flat 0.1%. Bid-ask spreads, minimum fees and taxes are not modelled separately.
- **Cash earns nothing** while a strategy is out of the market.
- **One stock at a time.** There is no portfolio, position sizing or stop-loss.
- **Overfitting is possible.** The app does not split data into training and test periods, so settings that look good on past prices may not work on new ones.
- **Warm-up periods differ.** Strategies with long windows start in cash, while buy and hold is invested from the first day.

## Possible improvements

- Choose settings on one period and test them on a later one
- Compare all strategies side by side for the same stock
- Automated tests for the signals and metrics



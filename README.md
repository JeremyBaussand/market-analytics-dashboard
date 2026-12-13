# Market Analytics Dashboard

Interactive Streamlit dashboard for analysing major equity indices: **CAC 40, Euro Stoxx 50, Nasdaq 100, Nikkei 225 and Kospi 200**.

Built in Python with pandas, NumPy, SciPy, scikit-learn and Matplotlib, using daily market data from Yahoo Finance (`yfinance`) and FinanceDataReader (Kospi 200).

## Pages

### 1. Market Overview (`Board.py`)
- 1M / 3M / 6M index returns
- 6-month price evolution
- Distribution of 1-year daily returns vs. a fitted normal distribution
- Mean daily return, annualised volatility and skewness

### 2. Comparison (`Comparison.py`)
- Correlation of daily returns between two indices (6 months and 1 year)
- Scatter plot of daily returns with linear regression (beta and intercept)
- Relative performance rebased to 100 over 6 months
- 6-month rolling annualised volatility

### 3. Forecasting (`Forecasting.py`)
- **Monte Carlo simulation**: 100,000 paths of a geometric Brownian motion calibrated on 5 years of log returns, giving a 30-day projection with a 70% simulation interval
- **Volatility regime classifier**: logistic regression (standardised features) predicting whether next-week realised volatility will be above its median, using 5-day and 20-day volatility, 5-day return and the VIX
  - Chronological train/test split with a gap to avoid look-ahead bias
  - Out-of-sample evaluation: AUC and log loss compared with a naive baseline
  - Live signal for the coming week: Calm / Neutral / Agitated

## Run locally

```bash
pip install streamlit yfinance finance-datareader pandas numpy scipy scikit-learn matplotlib
streamlit run Board.py
```

The pages use a shared theme module (`meridian_theme.py`).

## Author

Jérémy Baussand

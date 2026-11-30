import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

def evaluate_alpha(prices: pd.Series, lookback: int = 20) -> dict:
    # Extract underlying NumPy array to avoid Pandas index alignment overhead
    p = prices.to_numpy(dtype=np.float64)
    n = len(p)
    
    if n <= lookback:
        return {"Annualized Return": "0.00%", "Sharpe Ratio": 0.0, "Max Drawdown": "0.00%"}

    # 1. Fast percentage returns
    returns = np.empty(n, dtype=np.float64)
    returns[0] = 0.0
    returns[1:] = (p[1:] - p[:-1]) / p[:-1]

    # 2. Zero-copy rolling window calculations (ddof=1 matches Pandas .std())
    windows = sliding_window_view(p, window_shape=lookback)
    rolling_mean = windows.mean(axis=1)
    rolling_std = windows.std(axis=1, ddof=1)

    # Align prices with rolling windows (from index `lookback - 1` onward)
    valid_p = p[lookback - 1:]
    
    # Safe division to prevent ZeroDivisionError or NaN warnings on flat prices
    z_score = np.divide(
        valid_p - rolling_mean, 
        rolling_std, 
        out=np.zeros_like(rolling_mean), 
        where=rolling_std > 0
    )

    # 3. Vectorized signal generation & 1-period shift
    # signal[:-1] aligns day t's signal with day t+1's return
    signal = np.where(z_score < -1.0, 1.0, np.where(z_score > 1.0, -1.0, 0.0))
    
    strategy_returns = np.zeros(n, dtype=np.float64)
    strategy_returns[lookback:] = signal[:-1] * returns[lookback:]

    # 4. Annualized metrics (ddof=1 matches Pandas .std())
    ann_return = strategy_returns.mean() * 252.0
    ann_vol = strategy_returns.std(ddof=1) * np.sqrt(252.0)
    sharpe = round(float(ann_return / ann_vol), 3) if ann_vol > 0 else 0.0

    # 5. Fast drawdown using NumPy accumulate
    cum_returns = np.cumprod(1.0 + strategy_returns)
    running_max = np.maximum.accumulate(cum_returns)
    max_drawdown = round(float(np.min((cum_returns / running_max) - 1.0)), 4)

    return {
        "Annualized Return": f"{ann_return:.2%}",
        "Sharpe Ratio": sharpe,
        "Max Drawdown": f"{max_drawdown:.2%}"
    }

# Simulated price series test
np.random.seed(42)
mock_prices = pd.Series(100 + np.cumsum(np.random.normal(0, 1, 500)))
print(evaluate_alpha(mock_prices))

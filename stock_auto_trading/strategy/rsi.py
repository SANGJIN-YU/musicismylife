"""RSI(상대강도지수) 과매도/과매수 전략."""
from __future__ import annotations

import pandas as pd

from stock_auto_trading.strategy.base import Strategy


def compute_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()

    rs = avg_gain / avg_loss.replace(0, pd.NA)
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50)


class RsiStrategy(Strategy):
    """RSI가 과매도 기준선 아래로 내려가면 매수, 과매수 기준선 위로 올라가면 매도."""

    def __init__(self, period: int = 14, oversold: float = 30, overbought: float = 70):
        self.period = period
        self.oversold = oversold
        self.overbought = overbought
        self.name = f"RSI_{period}_{oversold}_{overbought}"

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        rsi = compute_rsi(df["close"], self.period)

        signals = pd.Series("hold", index=df.index, name="signal", dtype=object)
        signals[rsi < self.oversold] = "buy"
        signals[rsi > self.overbought] = "sell"
        signals.iloc[: self.period] = "hold"
        return signals

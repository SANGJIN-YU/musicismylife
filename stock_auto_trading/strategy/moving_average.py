"""이동평균 골든크로스/데드크로스 전략."""
from __future__ import annotations

import pandas as pd

from stock_auto_trading.strategy.base import Signal, Strategy


class MovingAverageCrossStrategy(Strategy):
    """단기 이동평균이 장기 이동평균을 상향 돌파하면 매수, 하향 돌파하면 매도."""

    def __init__(self, short_window: int = 5, long_window: int = 20):
        if short_window >= long_window:
            raise ValueError("short_window는 long_window보다 작아야 합니다.")
        self.short_window = short_window
        self.long_window = long_window
        self.name = f"MA_{short_window}_{long_window}_Cross"

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        short_ma = df["close"].rolling(self.short_window).mean()
        long_ma = df["close"].rolling(self.long_window).mean()

        above = short_ma > long_ma
        crossed_up = above & ~above.shift(1, fill_value=False)
        crossed_down = ~above & above.shift(1, fill_value=False)

        signals = pd.Series("hold", index=df.index, name="signal", dtype=object)
        signals[crossed_up] = "buy"
        signals[crossed_down] = "sell"

        warmup = self.long_window
        signals.iloc[:warmup] = "hold"
        return signals

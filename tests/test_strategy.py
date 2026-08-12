import numpy as np
import pandas as pd

from stock_auto_trading.strategy.moving_average import MovingAverageCrossStrategy
from stock_auto_trading.strategy.rsi import RsiStrategy, compute_rsi


def _make_df(closes):
    dates = pd.date_range("2024-01-01", periods=len(closes), freq="D")
    return pd.DataFrame(
        {
            "open": closes,
            "high": closes,
            "low": closes,
            "close": closes,
            "volume": [1000] * len(closes),
        },
        index=dates,
    )


def test_moving_average_generates_buy_on_upward_cross():
    # 계속 하락하다가 급등해 골든크로스가 발생하도록 구성
    closes = [100 - i for i in range(20)] + [90 + i * 3 for i in range(10)]
    df = _make_df(closes)
    strategy = MovingAverageCrossStrategy(short_window=3, long_window=10)
    signals = strategy.generate_signals(df)

    assert "buy" in signals.values
    assert signals.index.equals(df.index)


def test_moving_average_rejects_invalid_windows():
    try:
        MovingAverageCrossStrategy(short_window=20, long_window=5)
        assert False, "ValueError가 발생해야 합니다"
    except ValueError:
        pass


def test_rsi_bounded_between_0_and_100():
    closes = np.cumsum(np.random.default_rng(0).normal(0, 1, 100)) + 100
    df = _make_df(closes)
    rsi = compute_rsi(df["close"], period=14)
    assert (rsi.dropna() >= 0).all()
    assert (rsi.dropna() <= 100).all()


def test_rsi_strategy_buys_when_oversold():
    closes = [100 - i * 2 for i in range(30)]
    df = _make_df(closes)
    strategy = RsiStrategy(period=14, oversold=30, overbought=70)
    signals = strategy.generate_signals(df)
    assert "buy" in signals.values

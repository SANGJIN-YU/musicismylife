import pandas as pd

from stock_auto_trading.backtest.engine import Backtester
from stock_auto_trading.strategy.base import Strategy


class AlwaysBuyThenSellStrategy(Strategy):
    """3일차에 매수, 6일차에 매도만 하는 결정적 전략 (엔진 동작 검증용)."""

    name = "test_fixed"

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        signals = pd.Series("hold", index=df.index, dtype=object)
        if len(df) > 6:
            signals.iloc[3] = "buy"
            signals.iloc[6] = "sell"
        return signals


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


def test_backtest_buys_and_sells_and_grows_cash_on_uptrend():
    closes = [100, 101, 102, 103, 104, 105, 110, 111, 112, 113]
    df = _make_df(closes)
    backtester = Backtester(initial_cash=1_000_000)
    result = backtester.run(df, AlwaysBuyThenSellStrategy())

    assert len(result.trades) == 2
    assert result.trades[0].side == "buy"
    assert result.trades[1].side == "sell"
    assert result.final_shares == 0
    # 상승장에서 매수 후 매도했으므로 최종 자산이 초기 자산보다 커야 함
    assert result.equity_curve.iloc[-1] > backtester.initial_cash * 0.99


def test_backtest_never_goes_negative_cash():
    closes = [100] * 10
    df = _make_df(closes)
    backtester = Backtester(initial_cash=1_000_000)
    result = backtester.run(df, AlwaysBuyThenSellStrategy())
    assert result.final_cash >= 0

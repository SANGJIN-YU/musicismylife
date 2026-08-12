"""백테스트 성과 지표 계산."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class PerformanceMetrics:
    total_return_pct: float
    cagr_pct: float
    mdd_pct: float
    sharpe: float
    win_rate_pct: float
    num_trades: int

    def __str__(self) -> str:
        return (
            f"총수익률: {self.total_return_pct:.2f}%\n"
            f"연복리수익률(CAGR): {self.cagr_pct:.2f}%\n"
            f"최대낙폭(MDD): {self.mdd_pct:.2f}%\n"
            f"샤프비율: {self.sharpe:.2f}\n"
            f"승률: {self.win_rate_pct:.2f}% ({self.num_trades}회 매매)"
        )


def compute_metrics(
    equity_curve: pd.Series, trade_returns: list[float], trading_days_per_year: int = 252
) -> PerformanceMetrics:
    """equity_curve: 날짜별 총자산 Series. trade_returns: 매도 시점마다의 수익률(비율) 리스트."""
    if len(equity_curve) < 2:
        return PerformanceMetrics(0, 0, 0, 0, 0, 0)

    total_return = equity_curve.iloc[-1] / equity_curve.iloc[0] - 1

    num_days = (equity_curve.index[-1] - equity_curve.index[0]).days
    years = max(num_days / 365.25, 1 / 365.25)
    cagr = (equity_curve.iloc[-1] / equity_curve.iloc[0]) ** (1 / years) - 1

    running_max = equity_curve.cummax()
    drawdown = equity_curve / running_max - 1
    mdd = drawdown.min()

    daily_returns = equity_curve.pct_change().dropna()
    if daily_returns.std() > 0:
        sharpe = (daily_returns.mean() / daily_returns.std()) * np.sqrt(trading_days_per_year)
    else:
        sharpe = 0.0

    wins = [r for r in trade_returns if r > 0]
    win_rate = (len(wins) / len(trade_returns) * 100) if trade_returns else 0.0

    return PerformanceMetrics(
        total_return_pct=total_return * 100,
        cagr_pct=cagr * 100,
        mdd_pct=mdd * 100,
        sharpe=sharpe,
        win_rate_pct=win_rate,
        num_trades=len(trade_returns),
    )

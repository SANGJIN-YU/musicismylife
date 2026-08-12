"""전략 백테스트 엔진 (국내주식 기준, 전량매수/전량매도 방식)."""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from stock_auto_trading.backtest.metrics import PerformanceMetrics, compute_metrics
from stock_auto_trading.strategy.base import Strategy

# 국내주식 대략적인 거래비용: 매수/매도 수수료 + 매도 시 증권거래세
DEFAULT_COMMISSION_RATE = 0.00015
DEFAULT_SELL_TAX_RATE = 0.0018


@dataclass
class Trade:
    date: pd.Timestamp
    side: str  # buy | sell
    price: float
    quantity: int
    cash_after: float


@dataclass
class BacktestResult:
    equity_curve: pd.Series
    trades: list[Trade]
    metrics: PerformanceMetrics
    final_cash: float
    final_shares: int


@dataclass
class Backtester:
    initial_cash: float = 10_000_000
    commission_rate: float = DEFAULT_COMMISSION_RATE
    sell_tax_rate: float = DEFAULT_SELL_TAX_RATE
    trades: list[Trade] = field(default_factory=list, init=False)

    def run(self, df: pd.DataFrame, strategy: Strategy) -> BacktestResult:
        signals = strategy.generate_signals(df)

        cash = self.initial_cash
        shares = 0
        self.trades = []
        entry_price: float | None = None
        trade_returns: list[float] = []
        equity_values = []

        for date, row in df.iterrows():
            price = row["close"]
            signal = signals.loc[date]

            if signal == "buy" and shares == 0 and cash > 0:
                buyable_qty = int(cash / (price * (1 + self.commission_rate)))
                if buyable_qty > 0:
                    cost = buyable_qty * price * (1 + self.commission_rate)
                    cash -= cost
                    shares += buyable_qty
                    entry_price = price
                    self.trades.append(Trade(date, "buy", price, buyable_qty, cash))

            elif signal == "sell" and shares > 0:
                proceeds = shares * price * (1 - self.commission_rate - self.sell_tax_rate)
                cash += proceeds
                if entry_price:
                    trade_returns.append(price / entry_price - 1)
                self.trades.append(Trade(date, "sell", price, shares, cash))
                shares = 0
                entry_price = None

            equity_values.append(cash + shares * price)

        equity_curve = pd.Series(equity_values, index=df.index, name="equity")
        metrics = compute_metrics(equity_curve, trade_returns)

        return BacktestResult(
            equity_curve=equity_curve,
            trades=self.trades,
            metrics=metrics,
            final_cash=cash,
            final_shares=shares,
        )

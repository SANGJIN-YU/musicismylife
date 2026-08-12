"""주식 자동매매 시스템 CLI.

사용 예:
  python main.py backtest --code 005930 --start 20230101 --end 20241231 --strategy ma
  python main.py paper --code 005930 --strategy rsi
  python main.py live --code 005930 --strategy ma
"""
from __future__ import annotations

import argparse

from stock_auto_trading.api.kis_client import KisClient
from stock_auto_trading.backtest.engine import Backtester
from stock_auto_trading.config import load_credentials
from stock_auto_trading.data.history import load_ohlcv
from stock_auto_trading.strategy.moving_average import MovingAverageCrossStrategy
from stock_auto_trading.strategy.rsi import RsiStrategy
from stock_auto_trading.trading.engine import TradingEngine
from stock_auto_trading.trading.risk import RiskConfig
from stock_auto_trading.utils.logger import get_logger

logger = get_logger("main")


def build_strategy(name: str):
    if name == "ma":
        return MovingAverageCrossStrategy(short_window=5, long_window=20)
    if name == "rsi":
        return RsiStrategy(period=14, oversold=30, overbought=70)
    raise ValueError(f"알 수 없는 전략: {name} (ma|rsi 중 선택)")


def cmd_backtest(args: argparse.Namespace) -> None:
    df = load_ohlcv(args.code, args.start, args.end)
    strategy = build_strategy(args.strategy)
    backtester = Backtester(initial_cash=args.cash)
    result = backtester.run(df, strategy)

    print(f"\n=== 백테스트 결과: {args.code} / {strategy.name} ===")
    print(result.metrics)
    print(f"\n총 매매 횟수: {len(result.trades)}")
    for trade in result.trades[-10:]:
        print(f"  {trade.date.date()} {trade.side.upper():4s} {trade.quantity}주 @ {trade.price:,.0f}")


def cmd_paper(args: argparse.Namespace) -> None:
    creds = load_credentials("paper")
    client = KisClient(creds)
    strategy = build_strategy(args.strategy)
    engine = TradingEngine(
        client=client,
        strategy=strategy,
        stock_code=args.code,
        risk_config=RiskConfig(
            max_position_pct=args.max_position_pct,
            stop_loss_pct=args.stop_loss_pct,
            take_profit_pct=args.take_profit_pct,
        ),
        poll_interval_sec=args.interval,
    )
    engine.run_forever()


def cmd_live(args: argparse.Namespace) -> None:
    creds = load_credentials("real")
    client = KisClient(creds)
    strategy = build_strategy(args.strategy)
    engine = TradingEngine(
        client=client,
        strategy=strategy,
        stock_code=args.code,
        risk_config=RiskConfig(
            max_position_pct=args.max_position_pct,
            stop_loss_pct=args.stop_loss_pct,
            take_profit_pct=args.take_profit_pct,
        ),
        poll_interval_sec=args.interval,
        dry_run=args.dry_run,
    )
    engine.run_forever()


def main() -> None:
    parser = argparse.ArgumentParser(description="주식 자동매매 시스템")
    sub = parser.add_subparsers(dest="command", required=True)

    common_args = argparse.ArgumentParser(add_help=False)
    common_args.add_argument("--code", required=True, help="종목코드 (예: 005930)")
    common_args.add_argument("--strategy", default="ma", choices=["ma", "rsi"])

    p_backtest = sub.add_parser("backtest", parents=[common_args], help="과거 데이터로 전략 백테스트")
    p_backtest.add_argument("--start", required=True, help="YYYYMMDD")
    p_backtest.add_argument("--end", required=True, help="YYYYMMDD")
    p_backtest.add_argument("--cash", type=float, default=10_000_000)
    p_backtest.set_defaults(func=cmd_backtest)

    trading_common = argparse.ArgumentParser(add_help=False, parents=[common_args])
    trading_common.add_argument("--interval", type=int, default=60, help="시세 확인 주기(초)")
    trading_common.add_argument("--max-position-pct", dest="max_position_pct", type=float, default=1.0)
    trading_common.add_argument("--stop-loss-pct", dest="stop_loss_pct", type=float, default=0.05)
    trading_common.add_argument("--take-profit-pct", dest="take_profit_pct", type=float, default=0.10)

    p_paper = sub.add_parser("paper", parents=[trading_common], help="모의투자 계좌로 자동매매")
    p_paper.set_defaults(func=cmd_paper)

    p_live = sub.add_parser("live", parents=[trading_common], help="실전투자 계좌로 자동매매 (실제 자금 사용, 주의)")
    p_live.add_argument(
        "--dry-run", action="store_true", help="주문을 실제로 넣지 않고 신호만 로그로 출력"
    )
    p_live.set_defaults(func=cmd_live)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

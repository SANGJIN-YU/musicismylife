"""모의투자/실거래 공용 자동매매 엔진.

장중에 주기적으로 최근 시세를 조회해 전략 신호를 계산하고,
보유 포지션 유무 및 손절/익절 조건에 따라 KIS API로 주문을 실행한다.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from datetime import datetime, time as dtime

import pandas as pd

from stock_auto_trading.api.kis_client import KisClient
from stock_auto_trading.strategy.base import Strategy
from stock_auto_trading.trading.risk import (
    RiskConfig,
    calc_buy_quantity,
    should_stop_loss,
    should_take_profit,
)
from stock_auto_trading.utils.logger import get_logger

logger = get_logger(__name__)

MARKET_OPEN = dtime(9, 0)
MARKET_CLOSE = dtime(15, 30)


@dataclass
class PositionState:
    shares: int = 0
    entry_price: float = 0.0


@dataclass
class TradingEngine:
    client: KisClient
    strategy: Strategy
    stock_code: str
    risk_config: RiskConfig = field(default_factory=RiskConfig)
    poll_interval_sec: int = 60
    lookback_days: int = 90
    dry_run: bool = False

    def __post_init__(self) -> None:
        self.position = PositionState()
        if not self.client.creds.is_paper and not self.dry_run:
            if os.getenv("CONFIRM_REAL_TRADING") != "YES":
                raise RuntimeError(
                    "실전투자 모드입니다. 실수를 방지하기 위해 환경변수 "
                    "CONFIRM_REAL_TRADING=YES 를 명시적으로 설정해야 주문이 실행됩니다."
                )

    @staticmethod
    def is_market_open(now: datetime | None = None) -> bool:
        now = now or datetime.now()
        if now.weekday() >= 5:  # 토(5)/일(6)
            return False
        return MARKET_OPEN <= now.time() <= MARKET_CLOSE

    def _fetch_recent_df(self) -> pd.DataFrame:
        end = datetime.now().strftime("%Y%m%d")
        start = (datetime.now() - pd.Timedelta(days=self.lookback_days)).strftime("%Y%m%d")
        rows = self.client.get_daily_prices(self.stock_code, start, end)
        df = pd.DataFrame(rows)
        df = df.rename(
            columns={
                "stck_bsop_date": "date",
                "stck_oprc": "open",
                "stck_hgpr": "high",
                "stck_lwpr": "low",
                "stck_clpr": "close",
                "acml_vol": "volume",
            }
        )
        df["date"] = pd.to_datetime(df["date"])
        df = df.set_index("date").sort_index()
        for col in ("open", "high", "low", "close", "volume"):
            df[col] = df[col].astype(float)
        return df[["open", "high", "low", "close", "volume"]]

    def _sync_position_from_balance(self) -> None:
        balance = self.client.get_balance()
        for pos in balance["positions"]:
            if pos.get("pdno") == self.stock_code:
                qty = int(float(pos.get("hldg_qty", 0)))
                avg_price = float(pos.get("pchs_avg_pric", 0))
                self.position = PositionState(shares=qty, entry_price=avg_price)
                return
        self.position = PositionState()

    def run_once(self) -> None:
        self._sync_position_from_balance()
        df = self._fetch_recent_df()
        if df.empty:
            logger.warning("시세 데이터를 가져오지 못했습니다: %s", self.stock_code)
            return

        current_price = df["close"].iloc[-1]
        signal = self.strategy.latest_signal(df)
        logger.info(
            "[%s] 신호=%s 현재가=%s 보유수량=%s",
            self.stock_code,
            signal,
            current_price,
            self.position.shares,
        )

        if self.position.shares > 0:
            if should_stop_loss(self.position.entry_price, current_price, self.risk_config):
                logger.info("손절 조건 충족 -> 매도")
                self._execute("sell", self.position.shares)
                return
            if should_take_profit(self.position.entry_price, current_price, self.risk_config):
                logger.info("익절 조건 충족 -> 매도")
                self._execute("sell", self.position.shares)
                return

        if signal == "buy" and self.position.shares == 0:
            balance = self.client.get_balance()
            cash = float(balance["summary"].get("dnca_tot_amt", 0))
            qty = calc_buy_quantity(cash, current_price, self.risk_config)
            if qty > 0:
                self._execute("buy", qty)
            else:
                logger.info("매수 가능 수량이 0이라 주문하지 않습니다.")
        elif signal == "sell" and self.position.shares > 0:
            self._execute("sell", self.position.shares)

    def _execute(self, side: str, quantity: int) -> None:
        if self.dry_run:
            logger.info("[DRY-RUN] %s 주문 (수량=%s) 생략", side, quantity)
            return
        result = self.client.place_order(self.stock_code, side, quantity)
        if result.success:
            logger.info("%s 주문 성공: 주문번호=%s", side, result.order_no)
        else:
            logger.error("%s 주문 실패: %s", side, result.message)

    def run_forever(self) -> None:
        logger.info(
            "자동매매 시작: %s (모드=%s)",
            self.stock_code,
            "모의투자" if self.client.creds.is_paper else "실전투자",
        )
        while True:
            try:
                if self.is_market_open():
                    self.run_once()
                else:
                    logger.info("장 운영시간이 아닙니다. 대기합니다.")
            except Exception:
                logger.exception("자동매매 루프 중 오류 발생")
            time.sleep(self.poll_interval_sec)

"""포지션 사이징 및 손절/익절 판단."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RiskConfig:
    # 한 종목에 투입할 최대 현금 비중 (0~1)
    max_position_pct: float = 1.0
    # 손절 기준: 진입가 대비 -N% 이면 강제 매도
    stop_loss_pct: float = 0.05
    # 익절 기준: 진입가 대비 +N% 이면 강제 매도
    take_profit_pct: float = 0.10


def calc_buy_quantity(
    cash: float, price: float, risk_config: RiskConfig, commission_rate: float = 0.00015
) -> int:
    budget = cash * risk_config.max_position_pct
    if price <= 0 or budget <= 0:
        return 0
    return int(budget / (price * (1 + commission_rate)))


def should_stop_loss(entry_price: float, current_price: float, risk_config: RiskConfig) -> bool:
    if entry_price <= 0:
        return False
    return (current_price / entry_price - 1) <= -risk_config.stop_loss_pct


def should_take_profit(entry_price: float, current_price: float, risk_config: RiskConfig) -> bool:
    if entry_price <= 0:
        return False
    return (current_price / entry_price - 1) >= risk_config.take_profit_pct

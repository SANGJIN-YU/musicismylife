"""매매 전략 인터페이스.

새 전략을 추가하려면 Strategy를 상속하고 generate_signals()만 구현하면
백테스트/모의투자/실거래 엔진에 그대로 꽂아 쓸 수 있다.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Literal

import pandas as pd

Signal = Literal["buy", "sell", "hold"]


class Strategy(ABC):
    name: str = "base"

    @abstractmethod
    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        """df: index=날짜, columns=[open, high, low, close, volume].

        반환: df와 동일한 인덱스를 갖는 Series[Signal].
        각 시점까지의 데이터만으로 계산해야 한다 (미래 데이터 참조 금지).
        """
        raise NotImplementedError

    def latest_signal(self, df: pd.DataFrame) -> Signal:
        """실시간 매매에서 사용: 가장 최근 시점의 신호만 반환."""
        signals = self.generate_signals(df)
        if signals.empty:
            return "hold"
        return signals.iloc[-1]

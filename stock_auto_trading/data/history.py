"""백테스트용 과거 OHLCV 데이터 로더 (pykrx 사용, 인증 불필요)."""
from __future__ import annotations

import pandas as pd
from pykrx import stock


def load_ohlcv(stock_code: str, start_date: str, end_date: str) -> pd.DataFrame:
    """일별 OHLCV 데이터를 조회한다.

    stock_code: 종목코드 (예: '005930' 삼성전자)
    start_date/end_date: 'YYYYMMDD' 형식
    반환: index=날짜(DatetimeIndex), columns=[open, high, low, close, volume]
    """
    df = stock.get_market_ohlcv(start_date, end_date, stock_code)
    df = df.rename(
        columns={
            "시가": "open",
            "고가": "high",
            "저가": "low",
            "종가": "close",
            "거래량": "volume",
        }
    )[["open", "high", "low", "close", "volume"]]
    df.index.name = "date"
    return df


def get_stock_name(stock_code: str) -> str:
    return stock.get_market_ticker_name(stock_code)

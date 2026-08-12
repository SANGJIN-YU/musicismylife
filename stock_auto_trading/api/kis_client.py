"""한국투자증권(KIS) Open API 클라이언트.

국내주식 현재가 조회, 일별 시세, 잔고조회, 현금 매수/매도 주문을 지원한다.
실전투자/모의투자는 KisCredentials.is_paper 값에 따라 base_url과 tr_id가 자동으로 분기된다.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import requests

from stock_auto_trading.api.kis_auth import get_access_token, get_hashkey
from stock_auto_trading.config import KisCredentials

OrderSide = Literal["buy", "sell"]


@dataclass
class OrderResult:
    success: bool
    order_no: str | None
    message: str
    raw: dict


class KisApiError(RuntimeError):
    pass


class KisClient:
    def __init__(self, creds: KisCredentials):
        self.creds = creds

    # -- 내부 헬퍼 -----------------------------------------------------
    def _headers(self, tr_id: str, extra: dict | None = None) -> dict:
        headers = {
            "content-type": "application/json; charset=utf-8",
            "authorization": f"Bearer {get_access_token(self.creds)}",
            "appkey": self.creds.app_key,
            "appsecret": self.creds.app_secret,
            "tr_id": tr_id,
            "custtype": "P",
        }
        if extra:
            headers.update(extra)
        return headers

    def _get(self, path: str, tr_id: str, params: dict) -> dict:
        resp = requests.get(
            f"{self.creds.base_url}{path}",
            headers=self._headers(tr_id),
            params=params,
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("rt_cd") != "0":
            raise KisApiError(f"{path} 실패: {data.get('msg1')} ({data.get('rt_cd')})")
        return data

    # -- 시세 조회 -------------------------------------------------------
    def get_current_price(self, stock_code: str) -> dict:
        """국내주식 현재가 시세 조회 (tr_id: FHKST01010100)."""
        data = self._get(
            "/uapi/domestic-stock/v1/quotations/inquire-price",
            tr_id="FHKST01010100",
            params={
                "FID_COND_MRKT_DIV_CODE": "J",
                "FID_INPUT_ISCD": stock_code,
            },
        )
        return data["output"]

    def get_daily_prices(
        self, stock_code: str, start_date: str, end_date: str, period: str = "D"
    ) -> list[dict]:
        """국내주식 기간별 일/주/월 시세 조회 (tr_id: FHKST03010100).

        start_date/end_date는 YYYYMMDD 형식.
        """
        data = self._get(
            "/uapi/domestic-stock/v1/quotations/inquire-daily-itemchartprice",
            tr_id="FHKST03010100",
            params={
                "FID_COND_MRKT_DIV_CODE": "J",
                "FID_INPUT_ISCD": stock_code,
                "FID_INPUT_DATE_1": start_date,
                "FID_INPUT_DATE_2": end_date,
                "FID_PERIOD_DIV_CODE": period,
                "FID_ORG_ADJ_PRC": "0",
            },
        )
        return data["output2"]

    # -- 잔고 -------------------------------------------------------
    def get_balance(self) -> dict:
        """주식잔고조회. 실전 tr_id=TTTC8434R, 모의 tr_id=VTTC8434R."""
        tr_id = "VTTC8434R" if self.creds.is_paper else "TTTC8434R"
        data = self._get(
            "/uapi/domestic-stock/v1/trading/inquire-balance",
            tr_id=tr_id,
            params={
                "CANO": self.creds.account_no,
                "ACNT_PRDT_CD": self.creds.account_product_cd,
                "AFHR_FLPR_YN": "N",
                "OFL_YN": "",
                "INQR_DVSN": "02",
                "UNPR_DVSN": "01",
                "FUND_STTL_ICLD_YN": "N",
                "FNCG_AMT_AUTO_RDPT_YN": "N",
                "PRCS_DVSN": "01",
                "CTX_AREA_FK100": "",
                "CTX_AREA_NK100": "",
            },
        )
        return {"positions": data["output1"], "summary": data["output2"][0] if data["output2"] else {}}

    # -- 주문 -------------------------------------------------------
    def place_order(
        self, stock_code: str, side: OrderSide, quantity: int, price: int = 0
    ) -> OrderResult:
        """현금 매수/매도 주문. price=0 이면 시장가 주문.

        실전 tr_id: 매수 TTTC0802U / 매도 TTTC0801U
        모의 tr_id: 매수 VTTC0802U / 매도 VTTC0801U
        """
        if self.creds.is_paper:
            tr_id = "VTTC0802U" if side == "buy" else "VTTC0801U"
        else:
            tr_id = "TTTC0802U" if side == "buy" else "TTTC0801U"

        order_division = "01" if price == 0 else "00"  # 01=시장가, 00=지정가
        body = {
            "CANO": self.creds.account_no,
            "ACNT_PRDT_CD": self.creds.account_product_cd,
            "PDNO": stock_code,
            "ORD_DVSN": order_division,
            "ORD_QTY": str(quantity),
            "ORD_UNPR": str(price),
        }

        headers = self._headers(
            tr_id,
            extra={"hashkey": get_hashkey(self.creds, body)},
        )
        resp = requests.post(
            f"{self.creds.base_url}/uapi/domestic-stock/v1/trading/order-cash",
            headers=headers,
            json=body,
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        success = data.get("rt_cd") == "0"
        order_no = data.get("output", {}).get("ODNO") if success else None
        return OrderResult(
            success=success, order_no=order_no, message=data.get("msg1", ""), raw=data
        )

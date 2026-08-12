"""환경변수 기반 설정 로더."""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

REAL_BASE_URL = "https://openapi.koreainvestment.com:9443"
PAPER_BASE_URL = "https://openapivts.koreainvestment.com:29443"


@dataclass(frozen=True)
class KisCredentials:
    app_key: str
    app_secret: str
    account_no: str
    account_product_cd: str
    base_url: str
    is_paper: bool


def _require(name: str) -> str:
    value = os.getenv(name, "")
    if not value:
        raise RuntimeError(
            f"환경변수 {name} 가 설정되지 않았습니다. .env 파일을 확인하세요."
        )
    return value


def load_credentials(mode: str | None = None) -> KisCredentials:
    """mode: 'paper'(모의투자) 또는 'real'(실전투자). 미지정 시 TRADING_MODE 사용."""
    mode = (mode or os.getenv("TRADING_MODE", "paper")).lower()
    if mode not in ("paper", "real"):
        raise ValueError(f"알 수 없는 TRADING_MODE: {mode} (paper|real 중 하나여야 함)")

    if mode == "paper":
        return KisCredentials(
            app_key=_require("KIS_PAPER_APP_KEY"),
            app_secret=_require("KIS_PAPER_APP_SECRET"),
            account_no=_require("KIS_PAPER_ACCOUNT_NO"),
            account_product_cd=os.getenv("KIS_PAPER_ACCOUNT_PRODUCT_CD", "01"),
            base_url=PAPER_BASE_URL,
            is_paper=True,
        )

    return KisCredentials(
        app_key=_require("KIS_APP_KEY"),
        app_secret=_require("KIS_APP_SECRET"),
        account_no=_require("KIS_ACCOUNT_NO"),
        account_product_cd=os.getenv("KIS_ACCOUNT_PRODUCT_CD", "01"),
        base_url=REAL_BASE_URL,
        is_paper=False,
    )

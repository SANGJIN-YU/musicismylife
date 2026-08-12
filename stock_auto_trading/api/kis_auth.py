"""한국투자증권(KIS) Open API OAuth 접근 토큰 발급/캐싱.

동일 앱키로 토큰을 너무 자주 재발급하면 API가 거부하므로,
파일에 캐싱해 만료 전까지 재사용한다.
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from pathlib import Path

import requests

from stock_auto_trading.config import KisCredentials

_CACHE_DIR = Path(os.getenv("KIS_TOKEN_CACHE_DIR", "."))


@dataclass
class AccessToken:
    token: str
    expires_at: float  # epoch seconds

    @property
    def is_valid(self) -> bool:
        # 만료 5분 전에는 미리 갱신
        return time.time() < (self.expires_at - 300)


def _cache_path(creds: KisCredentials) -> Path:
    suffix = "paper" if creds.is_paper else "real"
    return _CACHE_DIR / f".kis_token_cache_{suffix}.json"


def _load_cached(creds: KisCredentials) -> AccessToken | None:
    path = _cache_path(creds)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text())
        token = AccessToken(token=data["token"], expires_at=data["expires_at"])
        return token if token.is_valid else None
    except (json.JSONDecodeError, KeyError, OSError):
        return None


def _save_cache(creds: KisCredentials, token: AccessToken) -> None:
    path = _cache_path(creds)
    path.write_text(json.dumps({"token": token.token, "expires_at": token.expires_at}))


def get_access_token(creds: KisCredentials, force_refresh: bool = False) -> str:
    """접근 토큰을 반환한다. 캐시가 유효하면 재사용하고, 아니면 새로 발급받는다."""
    if not force_refresh:
        cached = _load_cached(creds)
        if cached is not None:
            return cached.token

    resp = requests.post(
        f"{creds.base_url}/oauth2/tokenP",
        json={
            "grant_type": "client_credentials",
            "appkey": creds.app_key,
            "appsecret": creds.app_secret,
        },
        timeout=10,
    )
    resp.raise_for_status()
    body = resp.json()
    expires_in = int(body.get("expires_in", 86400))
    token = AccessToken(token=body["access_token"], expires_at=time.time() + expires_in)
    _save_cache(creds, token)
    return token.token


def get_hashkey(creds: KisCredentials, body: dict) -> str:
    """주문 등 POST 요청 위변조 방지를 위한 해시키 발급."""
    resp = requests.post(
        f"{creds.base_url}/uapi/hashkey",
        headers={
            "content-type": "application/json",
            "appkey": creds.app_key,
            "appsecret": creds.app_secret,
        },
        json=body,
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()["HASH"]

# musicismylife — 주식 자동매매 시스템

한국투자증권(KIS) Open API 기반의 국내주식 자동매매 시스템입니다.
전략 백테스트, 모의투자 자동매매, 실전투자 자동매매를 모두 지원합니다.

## 구성

```
stock_auto_trading/
  config.py            환경변수 기반 설정 (실전/모의 계좌 분기)
  api/
    kis_auth.py         OAuth 토큰 발급/캐싱, 해시키 발급
    kis_client.py        현재가/일별시세 조회, 잔고조회, 매수/매도 주문
  data/
    history.py           pykrx 기반 백테스트용 과거 OHLCV 데이터 로더
  strategy/
    base.py               전략 인터페이스 (Strategy)
    moving_average.py    이동평균 골든/데드크로스 전략
    rsi.py                 RSI 과매수/과매도 전략
  backtest/
    engine.py             백테스트 시뮬레이션 엔진
    metrics.py            CAGR/MDD/샤프비율/승률 계산
  trading/
    engine.py             모의/실전 공용 자동매매 루프 (장중 주기 실행)
    risk.py                포지션 사이징, 손절/익절 판단
  utils/logger.py
main.py                   CLI (backtest / paper / live)
tests/                     전략·백테스트 단위 테스트
```

## 설치

```bash
pip install -r requirements.txt
cp .env.example .env   # KIS API 앱키/시크릿/계좌번호 입력
```

[KIS Open API 포털](https://apiportal.koreainvestment.com)에서 실전투자용 앱키와
모의투자용 앱키를 각각 발급받아야 합니다 (서로 다른 키).

## 사용법

### 1. 백테스트 (네트워크로 pykrx를 통해 과거 시세를 가져와 전략을 검증)

```bash
python main.py backtest --code 005930 --start 20230101 --end 20241231 --strategy ma
python main.py backtest --code 005930 --start 20230101 --end 20241231 --strategy rsi --cash 5000000
```

### 2. 모의투자 자동매매 (KIS 모의투자 계좌로 실시간 신호 기반 자동 주문)

```bash
python main.py paper --code 005930 --strategy ma --interval 60
```

### 3. 실전투자 자동매매 (실제 자금 사용 — 주의)

실수 방지를 위해 `CONFIRM_REAL_TRADING=YES` 환경변수를 명시적으로 설정해야만
실전 주문이 나갑니다. 먼저 `--dry-run`으로 신호만 확인해보는 것을 권장합니다.

```bash
python main.py live --code 005930 --strategy ma --dry-run   # 주문 없이 신호만 로그 출력
CONFIRM_REAL_TRADING=YES python main.py live --code 005930 --strategy ma
```

공통 리스크 관리 옵션 (paper/live 공통):

- `--max-position-pct` : 종목당 투입 현금 비중 (기본 1.0 = 전액)
- `--stop-loss-pct` : 손절 기준 (기본 0.05 = -5%)
- `--take-profit-pct` : 익절 기준 (기본 0.10 = +10%)

## 전략 추가하기

`stock_auto_trading/strategy/base.py`의 `Strategy`를 상속해
`generate_signals(df) -> pd.Series["buy"|"sell"|"hold"]`만 구현하면
백테스트/모의투자/실거래 엔진에 그대로 사용할 수 있습니다.

## 테스트

```bash
pytest tests/ -v
```

## 주의사항

- 실전투자는 실제 손실이 발생할 수 있습니다. 반드시 백테스트와 모의투자로
  충분히 검증한 뒤 소액으로 시작하세요.
- 이 코드는 투자 자문이 아니며, 사용에 따른 손익은 전적으로 사용자 책임입니다.
- 네트워크가 제한된 샌드박스 환경에서는 KRX/KIS 외부 API 접근이 차단될 수
  있습니다. 실제 사용 시에는 인터넷이 열려있는 환경(로컬 PC, 서버 등)에서
  실행하세요.

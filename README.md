# musicismylife

곡 제목을 검색하고, 리스트에서 선택하면 바로 재생되는 웹 앱입니다. YouTube를 재생 소스로 사용합니다.

## 실행 방법

```bash
npm install
npm run dev
```

## YouTube Data API 키 발급 방법

검색 기능을 사용하려면 YouTube Data API v3 키가 필요합니다.

1. [Google Cloud Console](https://console.cloud.google.com/)에 접속해 새 프로젝트를 만들거나 기존 프로젝트를 선택합니다.
2. 좌측 메뉴에서 **APIs & Services → Library**로 이동해 "YouTube Data API v3"를 검색한 뒤 **Enable**을 클릭합니다.
3. **APIs & Services → Credentials**로 이동해 **Create Credentials → API key**를 클릭하면 키가 발급됩니다.
4. (권장) 발급된 키를 클릭해 **Application restrictions**와 **API restrictions**를 설정하여 이 키가 YouTube Data API v3에만, 필요하다면 특정 도메인/IP에서만 사용되도록 제한합니다.
5. 프로젝트 루트에 `.env` 파일을 만들고 아래처럼 키를 넣습니다 (`.env.example` 참고).

```bash
cp .env.example .env
```

```
VITE_YOUTUBE_API_KEY=발급받은_키
```

`.env`는 `.gitignore`에 포함되어 있어 커밋되지 않습니다. 키를 절대 코드나 커밋에 직접 넣지 마세요.

### 무료 사용량 한도

YouTube Data API는 하루 10,000 유닛의 무료 할당량을 제공합니다. `search` 요청 1회는 100 유닛을 소모하므로, 하루 약 100회 검색이 가능합니다.

## 구조

- `src/api/youtube.js` — YouTube Data API 검색 호출
- `src/components/SearchBar.jsx` — 검색창
- `src/components/SongList.jsx` — 검색 결과 리스트
- `src/components/Player.jsx` — 선택한 곡을 YouTube 임베드 플레이어로 재생
- `src/App.jsx` — 전체 흐름 연결 (검색 → 리스트 → 재생)

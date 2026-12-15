# 스카이엉클 방제 일지 (웹)

드론 항공방제 작업 일지 — 폰 브라우저와 사무실 PC 브라우저에서 같은 기록을 봅니다.

- 주소: https://kcg48742848-kang.github.io/skyuncle-spray/
- 로그인: Firebase 이메일/비밀번호 (계정은 대표님 1개)
- 데이터: Cloud Firestore (farmers = 농가대장, entries = 방제 기록)
  - 농가 개인정보(전화·주소)는 이 저장소에 없다. Firestore에만 있고, 로그인한 사용자만 읽는다.
- 확인서 엑셀: `templates/cert-N.xlsx` 는 대표님 공식 확인서 양식을 N줄짜리로 늘려 둔 빈 양식이다.
  브라우저에서 값만 채워 내려받으므로 서식·도장·인쇄영역이 그대로 유지된다.

## 폴더

- `index.html` 화면 전체 (로그인·입력·목록·확인서)
- `templates/` 확인서 빈 양식 (1~30줄)
- `assets/` 아이콘, `manifest.webmanifest`, `sw.js` — 홈 화면 추가·오프라인용
- `build/` 양식 생성(make_templates.py), 최초 농가대장 올리기(seed.py)

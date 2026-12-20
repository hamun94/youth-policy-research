# 📞 쉼터·복지현장 전화 대응 훈련 웹앱

청소년쉼터·사회복지현장 종사자가 **0원 · 서버 전송 0건(개인정보 0건)**으로 고난도·악성 민원 전화 대응을 연습할 수 있는 단일 파일 정적 웹앱입니다. 외부 API·CDN·폰트·이미지 호출이 전혀 없고, 모든 기능이 브라우저 안에서만 실행됩니다.

## 라이브 주소 (GitHub Pages)

- **앱 바로가기**: <https://hamun94.github.io/youth-policy-research/welfare-call-trainer/>
- GitHub 원본(main): <https://github.com/hamun94/youth-policy-research/tree/main/welfare-call-trainer>
- 대체 링크(htmlpreview): <https://htmlpreview.github.io/?https://github.com/hamun94/youth-policy-research/blob/main/welfare-call-trainer/index.html>

> 참고: 별도 저장소 `hamun94/welfare-call-trainer` 생성은 GitHub App 권한 제한(`Resource not accessible by integration (createRepository)`)으로 거절되어, 기존 공개 Pages 저장소 `hamun94/youth-policy-research`의 `gh-pages` 브랜치 아래 `welfare-call-trainer/` 하위 경로로 배포했습니다. 기존 페이지(루트 설문·`/consent/`·`/screening-review/` 등)는 그대로 유지했습니다.

## 핵심 요구사항 반영

### 1. 0원·무전송·안전 원칙
- 외부 API 호출·서버 전송 **0건** (단일 `index.html`, 인라인 CSS·JS, 데이터 URI 파비콘).
- 상단 안전 원칙 배너 3가지
  1. **100% 가상 시나리오** — 실제 청소년·보호자·민원인의 실명·연락처·사건 정보 입력 금지
  2. **연습용 피드백** — 법적·의료·신고 판단은 기관 매뉴얼·슈퍼비전 우선
  3. **1~3단계 난이도 조절** — 까다로운 질문 → 반복 추궁 → 고성·압박
- 연습 기록·우리 기관 시나리오·음성 설정은 브라우저 `localStorage`에만 저장하며 **초기화 버튼** 제공.

### 2. 기본 시나리오 5종 × 난이도 3단계(각 3~4턴)

| # | 시나리오 | 민원인 역할(가상) | 핵심 대응 포인트 |
|---|---|---|---|
| ① | 보호자의 입소 청소년 위치 추궁 | 보호자(가상) · 입소 청소년의 어머니 | 비밀보장 원칙·본인 확인 한계·정서적 안심·공식 절차 |
| ② | 상비약·응급처치 항의 | 보호자(가상) · 아이가 다쳤다며 항의 | 비의료인 처치 한계·동의·기록·의료 연계 |
| ③ | 야간 아웃리치·현장 활동 시비 | 지역주민(가상) · 가게 앞 야간 활동 항의 | 기관 신분·공공 위탁·지자체 공식 창구·감정 분리 |
| ④ | 반복 질문·책임 전가(고정형 반복 민원) | 반복 민원인(가상) · 확답 강요 | 한계 고지·서면/공식 창구·확답 회피·종료 기준 |
| ⑤ | 유관기관의 절차 생략 긴급 수용 압박 | 유관기관 실무자(가상) | 이용 기준·정원/안전 절차·대안 연계 |

- 난이도: **1단계 까다로운 질문**(3턴) / **2단계 반복 추궁**(4턴) / **3단계 고성·압박**(4턴)
- 시나리오마다 5개 핵심 대응 체크포인트(키워드 매칭), 주의 표현(과잉 확답·개인정보 노출) 감지, 턴별 모범 대응 예시 수록.

### 3. 두 가지 실전 훈련 모드
- **모드 A — 웹앱 자체 음성/텍스트 연습**
  - Web Speech API `speechSynthesis` 한국어 TTS: 켜기/끄기, 속도 조절(0.7~1.4×), 발화별·마지막 발화 다시 듣기. 미지원 브라우저는 안내만 표시.
  - 마이크 음성 입력(`SpeechRecognition`/`webkitSpeechRecognition`): 지원 브라우저에서 버튼으로 받아쓰기, 미지원 브라우저는 “지원하지 않아요 — 타이핑으로 연습” 안내 후 자연스럽게 폴백.
  - 직접 타이핑(Enter 전송·Shift+Enter 줄바꿈), **대응 팁 참고**(설정 화면·연습 화면 접이식).
  - 턴별 즉시 체크 피드백 + 실시간 체크포인트 현황, 종료 후 **자동 채점**(100점 만점, 주의 표현 1회당 -10), 체크포인트별 근거·주의 신호·턴별 ‘내 응답 vs 모범 대응 예시’ 비교.
  - 결과 저장 → 홈 ‘최근 연습 기록’(최대 20건, 새로고침 유지, 초기화 버튼).
- **모드 B — AI 음성 통화(피클·뮤즈·챗GPT) 역할극 프롬프트 복사**
  - `[📋 AI 음성 통화용 역할극 지시문 복사]` 버튼: 선택한 시나리오·난이도에 맞춘 지시문(가상 시나리오 고지·역할 유지·참고 발화·종료 후 체크리스트 피드백 지시)을 클립보드로 복사하고 미리보기 제공.
  - 설정 화면·연습 화면·결과 화면 모두에서 복사 가능. 클립보드 API가 막힌 환경은 `execCommand` 폴백 후 미리보기에서 직접 복사하도록 안내.

### 4. 우리 기관 시나리오 추가·수정·삭제 + JSON 공유
- **‘＋ 우리 기관 시나리오 추가’** 모달: 제목·아이콘·민원인 역할·상황 설명·대응 팁·난이도별 민원인 발화(1~3단계, 각 첫 멘트+후속 멘트 2개)·핵심 대응 체크포인트(이름+쉼표 구분 키워드, 기본 5개 + 추가/삭제 가능) 입력.
- 1단계 발화를 2·3단계에 복사하는 버튼, 필수값 검증, 수정(✏️)·삭제(🗑, 인라인 확인 모달).
- 추가한 시나리오도 기본 5종과 똑같이 **모드 A(음성/텍스트 연습 + 체크리스트 채점, 모범 답변 구성 가이드)**와 **모드 B(역할극 지시문 복사)**가 동작합니다.
- 저장은 서버 전송 없이 **`localStorage`**에만 저장(`wct.customScenarios.v1`). 입력 화면과 홈에 “실제 청소년·민원인의 실명·연락처·사건 정보는 입력하지 말고 가상 사례로만 작성하세요” 안내 표시.
- **`[⬇ 내보내기(.json)]` / `[⬆ 불러오기(.json)]`**: 우리 기관 시나리오를 `{app, version, exportedAt, scenarios}` JSON으로 내려받아 다른 직원 PC·폰에 불러오기(같은 id는 업데이트, 잘못된 파일은 안내). 서버 전송 0건.

### 5. 디자인·사용성
- 파랑·노랑·초록 계열의 밝고 단정한 한국어 실무 UI, `Pretendard` 지정(미설치 시 시스템 한글 폰트 폴백 — 외부 폰트 로드 없음).
- 모바일 세로(390×844)·데스크톱(1366×900) 모두 반응형, 가로 넘침 없음.
- 접근성: 글자 대비 4.5:1 이상, 버튼 최소 44px, 키보드 포커스 표시(`:focus-visible`), 모달 `role="dialog"`·ESC·배경 클릭 닫기, `aria-live` 상태 안내, `confirm()/alert()/prompt()` 미사용(자체 모달·토스트).

## 저장소 사용(localStorage 키)

| 키 | 내용 |
|---|---|
| `wct.customScenarios.v1` | 우리 기관 시나리오 배열 |
| `wct.history.v1` | 최근 연습 기록(최대 20건) — 결과 화면에서 ‘결과 저장’을 누를 때만 저장 |
| `wct.settings.v1` | TTS 켜기/끄기, 말하기 속도 |

## 파일 구성

| 경로 | 설명 |
|---|---|
| `index.html` | 완성된 단일 파일 웹앱 (외부 요청 0건) |
| `verify/verify.py` | Playwright 검증 스크립트(로컬 `--serve` / 라이브 `--base-url`) |
| `preview/` | 로컬 검증 스크린샷(데스크톱·모바일), `verify_report.json`, `custom_export.json` |
| `preview/live/` | 라이브 페이지 검증 스크린샷·리포트 |

## 검증

```bash
# 로컬 (내장 정적 서버)
LD_LIBRARY_PATH=/workspace/.libs/all:/workspace/.libs/usr/lib/x86_64-linux-gnu \
  python3 verify/verify.py --serve --shots preview

# 라이브
LD_LIBRARY_PATH=/workspace/.libs/all:/workspace/.libs/usr/lib/x86_64-linux-gnu \
  python3 verify/verify.py --base-url https://hamun94.github.io/youth-policy-research/welfare-call-trainer/ \
  --shots preview/live
```

검증 항목: 안전 배너·시나리오 5종·설정 화면·난이도 선택 강조·모드 B 프롬프트/클립보드·모드 A 4턴 연습·턴별/최종 채점(100점)·주의 신호·모범 예시 비교·결과 저장/기록 초기화/새로고침 유지·커스텀 시나리오 추가(검증 오류 포함)→연습→채점→프롬프트 복사→수정→삭제→JSON 내보내기/불러오기(잘못된 JSON 포함)·TTS 설정 유지·모바일/데스크톱 가로 넘침·콘솔 에러 0·페이지 예외 0·외부 요청 0.

### 검증 결과

- **로컬**: 82 / 82 통과 · 콘솔 에러 0 · JS 예외 0 · 외부 요청 0 (`preview/verify_report.json`)
- **라이브**(<https://hamun94.github.io/youth-policy-research/welfare-call-trainer/>): 82 / 82 통과 · 콘솔 에러 0 · JS 예외 0 · 외부 요청 0 (`preview/live/verify_report.json`, 스크린샷 `preview/live/`)
- 라이브 `index.html` md5 `0c040d7ba3b7fda0210f8948e63ffaf9` = 로컬본과 바이트 일치 (129,208바이트)

## 배포 위치

- `hamun94/youth-policy-research` `gh-pages` 브랜치 `welfare-call-trainer/index.html` → <https://hamun94.github.io/youth-policy-research/welfare-call-trainer/>
- `hamun94/youth-policy-research` `main` 브랜치 `welfare-call-trainer/` (원본·README·verify)
- 루트 Pages(6종 웹 설문 등)와 `/consent/`, `/screening-review/`는 변경하지 않음.

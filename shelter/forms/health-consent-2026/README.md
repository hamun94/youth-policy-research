# 전문가 연구참여 동의서 — 웹 전자서명 페이지

의정부시일시청소년쉼터(이동형) ‘포텐(FORTEN)’ · 사단법인 청소년문화공동체 십대지기
2026년 의정부시일시청소년쉼터(이동형) 기초연구 — **전문가 연구참여 동의서(2부)** 참여자용 온라인 전자서명 페이지입니다.

- **라이브 주소**: <https://hamun94.github.io/youth-policy-research/consent/>
- (대체) htmlpreview: <https://htmlpreview.github.io/?https://github.com/hamun94/youth-policy-research/blob/main/shelter/forms/health-consent-2026/index.html>
- 저장소 경로
  - `main`: `shelter/forms/health-consent-2026/{index.html, Code.gs, README.md}`
  - `gh-pages`: `consent/index.html` (루트 `index.html` 6종 설문지·`screening-review/` 는 그대로)

## 원문

- `downloads/전문가_연구참여_동의서_안.hwpx` (`documents/전문가-연구참여-동의서-안/build_consent.py`) **2부 4~5쪽**
  — ‘연구 참여 안내문’ + ‘전문가 연구참여 동의서 1~9번(모두 필수)’ + ‘서명’ 표 + ‘동의서 사본 1부…’ 문장을 **원문 그대로** 반영했습니다.
- `build/data.py` 의 `SECTION2` 는 `build_consent.py` 2부를 AST 로 그대로 옮긴 문자열(문단 37개 + 동의 표 1~9번 + 서명표)이며, `build/build.py` 가 주입합니다.
- 원문에 빈칸으로 둔 부분(`(　　　　)원` 사례비 금액, `기관 연락처: (　　　　　　　　)`, `연구윤리 문의: (…, 　　　　　　　　)`)은 **원문 그대로** 두었습니다. 배부 전에 소장님이 값을 채우시려면 `build/data.py` 의 해당 문자열을 고친 뒤 `python3 build/build.py` 로 다시 빌드합니다.

## 화면 구성 (모바일 390px 우선 · PC 1280px 겸용)

1. **연구 참여 안내문** — 2부 ‘연구 참여 안내문’ 전체(연구 제목·목적, 참여 방법 1·2차, 참여는 자유, 비밀보장과 개인정보, 비밀보장의 한계, 참여에 따른 부담과 도움, 보상, 연구 결과 활용, 문의처).
2. **전문가 연구참여 동의서 (1~9번 모두 필수)**
   - `전체 동의` ↔ 개별 1~9번 **양방향 동기화**(전체 체크 → 9개 모두 체크, 하나라도 해제 → 전체 해제, 9번까지 체크 → 전체 자동 체크).
   - 9개 중 하나라도 비어 있으면 제출 차단 + `미체크: N번` 안내·해당 카드 강조.
   - 9번(AI 보조처리 동의)도 필수 — 2026-12-20 원문 개정 반영.
3. **서명** — 참여자 정보 + 전자서명 패드
   - 입력: **소속·직군**, **성명**, **휴대전화 뒷자리 4자리**(숫자만 4자리 · `1·2차 설문 참여 확인과 사례비 대조용` 안내), **동의서 사본 교부 희망 여부**(`예 (전자 사본 포함)` → 이메일 주소 등 연락처/희망 방식 메모 필수 · `아니오`).
   - 서명표(구분·소속·직군·성명·서명·날짜·참여자·동의를 받은 연구자)를 화면에 그대로 두고, 소속·직군·성명·날짜(오늘 KST)는 입력값으로 자동 채워집니다. 연구자 서명은 ‘담당 연구자가 확인(수락) 후 기입’으로 안내.
   - **HTML5 Canvas 서명 패드**(`touch-action:none`, Pointer Events + 구형 브라우저 터치 대체, `지우기` 버튼): 손가락·마우스 모두 가능, 획을 저장해 다시 그리기와 무관하게 1,000×400 좌표계로 매끄럽게 그림. PNG dataURL 은 잉크 영역을 잘라내고(트림·흰 배경) 가로 700px 이하로 압축(~10~35KB).
4. **제출 전 확인** — 참여자 정보·사본 교부·동의(1~9번 각각 동의 ✓ / 미체크)·서명 미리보기·날짜 확인 → `제출하기`.
5. **제출 결과** — `제출ID`, 제출 내역 요약, 서명 미리보기, **응답 내역 복사 / JSON 파일 저장 / 텍스트 파일 저장** fallback(`APPS_SCRIPT_URL` 미설정·전송 실패 시 자동 펼침, 성공 시에도 열어 백업 가능) + `처음부터 다시 작성`.
   - 입력 내용은 `localStorage`/`sessionStorage` 에 저장하지 않습니다(기기 공유 시 흔적 방지). 작성 중 창을 닫으면 `beforeunload` 경고.

## 제출 처리 (Google Sheets)

- `index.html` 상단 설정(기존 6종 설문·문항 검토 페이지와 **같은 웹앱 URL**):

  ```js
  const APPS_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbxHU4NbdXqPHFGuct4fd0jr9u9WnMPUIG-VUNELWysSzHUOvQP35DpS-ss32azQembD/exec";
  ```

- `fetch(APPS_SCRIPT_URL, {method:"POST", mode:"no-cors"})` 로 보내는 JSON:

  ```json
  {
    "app": "health-consent-web", "version": "1.0",
    "survey_type": "8",
    "survey_title": "전문가 연구참여 동의서 — 2026년 의정부시일시청소년쉼터(이동형) 기초연구",
    "sheet_tab": "8_전문가_동의서",
    "submission_id": "…uuid…", "submitted_at": "2026-12-20 20:40:12", "submitted_at_iso": "…",
    "page_url": "…", "locale": "ko-KR",
    "columns": [ …17개… ],
    "answers": { …17개… }
  }
  ```

### 시트 열 17개 (관리 열 7개 뒤에 붙음 · 헤더 7 + 17 = 24열)

| # | id | 시트 헤더(라벨) | 값 |
|---|---|---|---|
| 1 | `affiliation` | `소속·직군` | 참여자 입력 |
| 2 | `name` | `성명` | 참여자 입력 |
| 3 | `phone_last4` | `휴대전화_뒷자리_4자리` | 숫자 4자리 |
| 4 | `copy_yesno` | `사본교부_희망` | `예` / `아니오` |
| 5 | `copy_contact` | `사본교부_연락처·방식` | `예`일 때 메모 |
| 6 | `consent_1` | `동의_1_연구목적·방법_이해` | `동의` |
| 7 | `consent_2` | `동의_2_자발적_참여_불이익_없음` | `동의` |
| 8 | `consent_3` | `동의_3_문항_건너뛰기·중단_가능` | `동의` |
| 9 | `consent_4` | `동의_4_민감정보_수집·처리` | `동의` |
| 10 | `consent_5` | `동의_5_개인정보_보호·보관·폐기` | `동의` |
| 11 | `consent_6` | `동의_6_개인정보_미기재·비밀보장_한계` | `동의` |
| 12 | `consent_7` | `동의_7_익명_인용·활용` | `동의` |
| 13 | `consent_8` | `동의_8_참여_철회·자료_제외·폐기` | `동의` |
| 14 | `consent_9` | `동의_9_AI_보조처리` | `동의` |
| 15 | `sign_date` | `서명_일자` | `YYYY-MM-DD` (KST 오늘) |
| 16 | `signature` | `참여자_서명` | `data:image/png;base64,…` (트림·압축 PNG) |
| 17 | `form_version` | `동의서_판본` | `안(案) v1 · 2026. 12. 20.` |

관리 열(Code.gs 공통): `제출시각(응답기기)`, `접수시각(서버)`, `설문번호`(`8`), `설문명`, `제출ID`, `응답언어`, `쪽 주소`.

## Code.gs 변경 (2026-12-20 · 통합 스크립트)

`documents/health-screening-review-web/Code.gs` 를 고쳐 아래 7개 파일을 **모두 같은 내용으로 통일**했습니다(md5 `d301c1456e7971beff0b20850a456fbd`):
`documents/health-screening-review-web/Code.gs`, `documents/health-special-web-survey/Code.gs`, `documents/health-consent-web/Code.gs`, `repo-youth` 의 `shelter/forms/{health-screening-review-2026, health-special-2026, health-consent-2026}/Code.gs`, `gh-pages` 루트 `Code.gs`.

1. `SHEET_TABS["8"] = "8_전문가_동의서"` 추가.
2. `doGet(e)` 확장 — 파라미터가 없으면 기존대로 `"OK"` 텍스트 반환.
   - `?action=list&tab=8_전문가_동의서` (또는 `tab=8`, `?survey_type=8`, `?action=list`) → JSON:

     ```json
     { "ok": true, "tab": "8_전문가_동의서", "count": 2,
       "headers": ["제출시각(응답기기)", …총 24개…],
       "rows": [ { "제출ID": "…", "성명": "홍길동", …, "참여자_서명": "data:image/png;base64,…" } ] }
     ```

   - **조회는 8_전문가_동의서 탭만 허용**합니다. 다른 탭(1~7) 요청은 `{"ok":false,"error":"조회는 8_전문가_동의서 탭만 지원합니다: …"}` 로 거부하며, `survey_type=7` 처럼 조회 파라미터가 아니면 예전처럼 `"OK"` 만 돌려줍니다.
   - 선택 보호: Apps Script **[프로젝트 설정 → 스크립트 속성]** 에 `LIST_KEY` 를 넣어 두면 조회에 `&key=<LIST_KEY>` 가 일치할 때만 응답합니다(비어 있으면 키 없이 허용 — 기존 동작). 관리 미니앱의 `POST api/settings {list_key}` 로 키를 저장하면 미니앱 백엔드가 조회 시 자동으로 붙입니다.
3. `readTab_`(헤더 기준 객체 배열) · `getListKey_`(스크립트 속성) · `jsonOut_` 도우미 추가.

### Apps Script 재배포 안내 (소장님)

1. Google 스프레드시트 → **[확장 프로그램 → Apps Script]** → 기존 `Code.gs` 전체를 새 파일 내용으로 바꿔 붙여넣고 저장.
2. **[배포 → 배포 관리 → 수정(연필) → 버전: 새 버전 → 배포]**. (배포 주소는 그대로 유지됩니다.)
3. 웹 앱 액세스 권한은 기존처럼 **모든 사람**(웹 설문과 같은 URL).
4. 확인: 브라우저에서 `<웹앱URL>?action=list&tab=8_전문가_동의서` 를 열면 `{"ok":true,"tab":"8_전문가_동의서","count":0,"headers":[],"rows":[]}` (아직 제출이 없을 때)가 보입니다. `?action=list` 없이 `<웹앱URL>` 만 열면 예전처럼 `OK`.
5. 선택: 조회를 키로 막으려면 스크립트 속성 `LIST_KEY` 를 정하고, 관리 미니앱에서 그 키를 저장합니다(미니앱 `api/settings`).
6. **재배포 전에도** 동의서 웹페이지는 제출 결과 화면의 `응답 내역 복사 / JSON 파일 저장` 백업으로 응답을 받을 수 있습니다. 재배포 전 상태에서는 미니앱의 ‘시트에서 새로 불러오기’가 “아직 새 버전으로 배포되지 않았습니다” 안내를 보여 주며, `JSON 붙여넣기` 로 백업 JSON(또는 조회 JSON)을 불러와 수락·PDF 생성을 할 수 있습니다.

## 파일

| 파일 | 설명 |
|---|---|
| `index.html` | 완성된 단일 파일 정적 HTML (외부 CDN·폰트 없음, CSS·JS·원문 데이터 내장, 약 72KB) |
| `Code.gs` | 통합 Apps Script (`SHEET_TABS` 1~8 · `doGet` 관리 조회) |
| `build/data.py` | 2부 원문 블록(`SECTION2`)·동의 1~9번(`CONSENT_ITEMS`)·시트 열 17개(`COLUMNS`) |
| `build/template.html` | 화면 CSS·JS 템플릿 |
| `build/build.py` | `python3 build/build.py` → `index.html` 재생성 (원문·동의 표 일치 assert) |
| `build/verify.py` | Playwright 검증(390×844 모바일 + 1280 데스크톱) — 로컬 `python3 build/verify.py`, 라이브 `--url <URL> --live` |
| `build/test_codegs.py` | Code.gs 모의 검증 — 8_전문가_동의서 저장 · doGet 목록 조회 · LIST_KEY |
| `build/smoke.py` | 빠른 스크린샷(전송 주소 비운 임시 사본) |
| `preview/` | 검증 중 찍은 스크린샷(모바일·데스크톱) |

## 검증

- **로컬 Playwright** `python3 build/verify.py` — **96 / 96 통과** (390×844):
  - 단일 파일(외부 리소스 0) · 제목·`robots noindex,nofollow` · 기관 표기 · 390px 가로 넘침 0
  - **2부 원문 전수 대조(37개 문단)** + 동의 1~9번 문구 원문 그대로 + ‘1~9번 모두 필수 동의입니다.’ + 서명표 라벨
  - 전체 동의 ↔ 개별 1~9번 양방향 동기화 · 미체크 차단(`미체크: 5번`) · 항목별 오류 안내
  - 소속·직군·성명·휴대전화 뒷자리 4자리(숫자만·4자리 차단)·사본 교부 예/아니오 + 예일 때 메모 필수
  - HTML5 Canvas 서명 패드: 마우스 드로잉, `pointerType:"touch"` 합성 드로잉, 지우기 초기화, PNG dataURL(트림·디코드, 12~35KB), 확인 화면 미리보기
  - 제출 전 확인 요약 · localStorage/sessionStorage 저장 0
  - payload `survey_type "8"` · `sheet_tab "8_전문가_동의서"` · `columns 17` · `answers 17`(동의 1~9 `동의`, 서명 dataURL, 서명일자 KST 오늘, 판본)
  - 제출(unconfigured → 경고) 결과 화면 · 응답 내역 복사(클립보드) · JSON 저장(제출ID·서명 포함) · 텍스트 저장 · 다시 작성 초기화
  - JS 오류 0 · 로컬 POST 0 (전송 주소 비운 임시 사본으로 검증, 원본 `APPS_SCRIPT_URL` 유지)
  - 데스크톱 1280px: 가로 넘침 0 · 카드 폭 ≤ 780px · 상단 우측 문구 표시
- **Code.gs 모의 검증** `python3 build/test_codegs.py` — **33 / 33 통과**: 8_전문가_동의서 탭·헤더 24열·행 저장(동의 1~9·서명 dataURL·서명일자·판본), 수식 인젝션 방지, `doGet()` 기본 `OK`, `?action=list&tab=8_전문가_동의서`/`tab=8`/`survey_type=8`/`action=list` 목록 JSON(rows 2건·서명 dataURL 포함), 다른 탭(1·7) 조회 거부, `survey_type=7` → `OK`, 빈 시트 `count 0`, `LIST_KEY` 없음/오답 거부·정답 허용.
- **문항 검토 페이지 회귀** `documents/health-screening-review-web/build/test_codegs.py` — **24 / 24 통과** (같은 Code.gs 로 7_스크리닝검토·6종 1번 탭 호환).
- **라이브 검증**: 아래 배포 기록 참고.

## 배포 기록

### 2026-12-20 — 전문가 연구참여 동의서 웹 전자서명 페이지 최초 배포

- 신규: `shelter/forms/health-consent-2026/{index.html, Code.gs, README.md}` (main), `consent/index.html` (gh-pages).
- `Code.gs` 통합 업데이트(8_전문가_동의서 · `doGet` 관리 조회 · LIST_KEY) — 7개 파일 동일 md5 `d301c1456e7971beff0b20850a456fbd`. **Apps Script 재배포 필요.**
- 로컬 검증 `build/verify.py` **96 / 96**, `build/test_codegs.py` **33 / 33**, 문항 검토 `test_codegs.py` **24 / 24**.
- live: `build/verify.py --url https://hamun94.github.io/youth-policy-research/consent/ --live` **58 / 58 통과** (POST 0 · JS 오류 0), 라이브 `index.html` md5 `ea46c8f357d7fcd749a8b4807a18bc1a` (로컬과 바이트 일치).
- 배포 커밋: `main` `a4641fc`, `gh-pages` `b31c77d`.


### 2026-12-20 — 챗GPT 문구·가독성 검토 반영 (#29883)

검토 보고서 G장(전문가 연구참여 동의서) 중 개인정보 5요소(휴대전화 뒷자리 4자리·보유기간 2027년 2월·식별번호 별도 DB·연구책임자 취급·전체 동의)를 유지하면서 표현을 정확하게 다듬었습니다. `build/data.py`의 2부 안내문·동의 1~9번 원문과 `build/template.html` 문구를 함께 고쳐 `build/verify.py`의 `build/data.py` 전수 대조가 그대로 통과합니다.

- 연구 참여 안내문·연구 목적·참여 방법(1·2차 소요 시간, 7단계 → 단계별 전환, 대상별 예상 시간은 각 첫 화면 안내), 참여 중단·철회 구분(`설문 응답 중에는 언제든 참여를 중단할 수 있습니다. 제출 후에도 연구 종료 전까지 참여 철회를 요청할 수 있으며, 철회를 요청하면 해당 자료를 분석에서 제외하고 폐기합니다.`).
- `참여자 코드 관리`(응답 자료와 참여자 확인 정보 분리), 휴대전화 뒷자리 4자리 사용 범위(`참여 확인과 미참여자 안내에 사용`, 분석 미사용), 보유기간(`개인정보와 응답 자료`), 분석용 DB 분리, 취급자(`연구책임자(오경옥 소장)가 취급하며, 접근 권한을 관리`), 비밀보장 한계(`안전과 법령상 의무에 지장이 없는 범위에서 … 먼저 알리겠습니다.`), 부담·도움, 보상 문구 정리.
- 동의 1·3·5·6·7·8·9번: 연구 목적·방법, 중단·철회, 개인정보 보호(분리 관리 명시), 개인 식별 정보 미기재(안내 확인), 비식별 처리 후 인용, 철회 시 분석 제외·폐기, AI 보조처리(`개인을 알아볼 수 없도록 처리한 자료를 요약·분류하는 등…`) 문구 정리.
- 서명 단계: `아래 참여자 정보를 입력한 뒤, 서명란에 손가락이나 마우스로 서명해 주세요.`, `동의서 사본을 받으시겠습니까?`(예(전자 사본 포함) / 아니오), `사본을 받을 이메일 주소 또는 수령 방법`, `연구자 서명과 날짜는 담당 연구자가 제출 내용을 확인한 뒤 기재합니다.`, 제출 결과 `담당 연구자가 제출 내용을 확인한 뒤 서명된 동의서 PDF를 생성합니다.`
- **검증**: `build/verify.py` 로컬 **96 / 96 통과**(JS 오류 0·POST 0).

- **배포**: `main` `c0f99a5`, `gh-pages` `9b75c93`. 라이브 검증 `build/verify.py --url https://hamun94.github.io/youth-policy-research/consent/ --live` **58 / 58 통과**(POST 0·JS 오류 0) — 라이브 `index.html` 72,262바이트 = 로컬과 바이트 일치(md5 `17d698277109484627a4304e2d3a3997`).


### 2026-12-20 밤 — 클로드 핵심 수정·불필요한 부분 삭제 (#29994·#29999)

성인 전문가 대상에 맞지 않거나 중복인 부분을 삭제·정리하고, 클로드 검토 핵심 수정을 반영했습니다. **개인정보 5요소**(휴대전화 뒷자리 4자리·보유기간 2027년 2월·식별번호 별도 DB·연구책임자 취급·필수 동의)는 유지했습니다.

- **청소년상담 전화 1388 삭제** — “응답 후에도 마음이 불편하거나 도움이 필요하면 연구책임자에게 알려 주세요”만 유지(‘연구자’ → ‘연구책임자’).
- **연구윤리(IRB) 문의 빈칸 삭제** — `문의처  연구책임자: 오경옥(포텐 소장)　연락처: 010-9272-1873`만 남김(연구책임자 연락처, IRB 없이 진행하는 내부 기초연구). (2026-12-21 기관 대표번호에서 연구책임자 휴대전화로 변경)
- **참여에 대한 보상 빈칸 삭제** — `기관 규정에 따른 자문료(사례비)를 지급합니다(외부 전문가 10만 원 기준, 내부 직원·직군별 기준은 참여 안내 시 별도 안내)…`.
- **하단 `동의서 사본 1부를 참여자에게 드렸습니다. ☐ 예 (전자 사본 포함)` 문장 삭제** — 웹에서 이미 `동의서 사본을 받으시겠습니까?`를 고름(`SECTION2`는 서명표에서 끝남, `build.py` 구조 확인 갱신).
- **동의 3번·8번 중복 통합 → 동의 1~8번(8개 항목)** — 3번 `…제출 후에도 연구 종료 전까지 참여 철회를 요청할 수 있으며, 철회를 요청하면 제 자료를 분석에서 제외하고 폐기합니다.`, 4번 `현장 경험·사례 등 민감한 내용이 포함될 수 있는 응답…`, 8번 AI 보조처리. `CONSENT_ITEMS`·`COLUMNS` 16개(동의_8_AI_보조처리)·`template.html`의 `1~9`/`9개`→`1~8`/`8개`.
- **연구 목적 문장(H-11)** — `특정 기관이나 개인을 평가하려는 연구가 아니라, 연계 절차와 지원 체계를 개선하기 위한 의견 수집입니다.`
- **검증**: `build/verify.py` 로컬 **105 / 105**, `build/test_codegs.py` **33 / 33**, 라이브 `build/verify.py --url https://hamun94.github.io/youth-policy-research/consent/ --live` **66 / 66**(POST 0·JS 오류 0).
- **배포**: `main` `fc3c552`, `gh-pages` `fb098c8` — 라이브 `index.html` 71,262바이트 · md5 `17f8f8ff6cadb2c54241afcc3b2bc41b` = 로컬과 바이트 일치.
- **연동 문서·미니앱**: `documents/전문가-연구참여-동의서-안/build_consent.py` → `downloads/전문가_연구참여_동의서_안.hwpx` 6쪽·19,807바이트(`rhwp verify` 38 / 38), 서명 관리 미니앱 `1cf59a6c-0cb2-41d5-b4d2-2e0a9db94b5b`(PDF 원문 `consent_text.py` 8항목·`consent_pdf.py`·`app.py` `CONSENT_LABELS` 8개 + 예전 9항목 헤더 호환 별칭·`index.html` 8개 표시) 갱신, `test_backend.py` **84 / 84** · `test_ui.py` **78 / 78**.


### 2026-12-21 — 문의처 연락처를 연구책임자 휴대전화(010-9272-1873)로 변경

소장님이 전문가 연구참여 동의서 문의처 연락처를 기존 `031-871-1318`에서 `010-9272-1873`으로 변경 확정했습니다. 보상 문구(`외부 전문가 10만 원 기준…`)는 그대로입니다.

- `build/data.py` `SECTION2` 문의처 문단: `**문의처**  연구책임자: 오경옥(포텐 소장)　연락처: 010-9272-1873` → `python3 build/build.py` 로 `index.html` 재생성(71,263바이트 · md5 `ee0e1787ce4b7cfd213f82a457613067`).
- `build/verify.py`: 문의처 검증을 새 번호(`010-9272-1873`) 포함으로 바꾸고, 「문의처: 예전 번호(031-871-1318) 없음」 검사 1개 추가.
- **검증**: 로컬 `build/verify.py` **106 / 106 통과**(JS 오류 0 · POST 0), 라이브 `build/verify.py --url https://hamun94.github.io/youth-policy-research/consent/ --live` **67 / 67 통과**(POST 0 · JS 오류 0). 라이브 `index.html` md5 `ee0e1787ce4b7cfd213f82a457613067` = 로컬과 바이트 일치, 라이브 응답에 `031-871-1318` **0건** · `010-9272-1873` 1건(안내문 문의처).
- **배포**: `main` `5b0b91b`, `gh-pages` `7622628`.
- **연동 문서·미니앱**: `documents/전문가-연구참여-동의서-안/build_consent.py` → `downloads/전문가_연구참여_동의서_안.hwpx` 6쪽·19,808바이트(`rhwp verify` **39 / 39** — 새 번호 포함·예전 번호 없음 추가), 서명 관리 미니앱 `1cf59a6c-0cb2-41d5-b4d2-2e0a9db94b5b` 의 PDF 원문 `consent_text.py` 문의처 문자열 갱신 후 `mini-app update`.

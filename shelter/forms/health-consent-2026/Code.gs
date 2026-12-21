/**
 * 2026년 건강특화 연구 — 6종 웹 설문 · 건강 스크리닝 문항 검토 · 전문가 연구참여 동의서 저장 (Google Apps Script)
 *  6종: 1차 서비스 개선 웹 설문 (1~6번)
 *  문항 검토: 1차 문진표(2018) · 2차 문진표(2018) · 3차 약식 스크리닝(2026 포텐) (7번)
 *  전문가 연구참여 동의서: 웹 전자서명 동의서(1~8번 필수 · 참여자 서명 dataURL) (8번)
 * 의정부시일시청소년쉼터(이동형) ‘포텐(FORTEN)’ · 사단법인 청소년문화공동체 십대지기
 * ---------------------------------------------------------------------------
 * 하나의 스프레드시트에 설문 번호별 탭으로 나누어 한 줄씩 누적 저장한다.
 *   "1"~"6" → 6종 웹 설문, "7" → 7_스크리닝검토(건강 스크리닝 문항 검토), "8" → 8_전문가_동의서
 * - 이미 배포된 스크립트를 고칠 때: [배포 → 배포 관리 → 수정 → 새 버전]으로 다시 배포하면 주소가 그대로 유지됩니다.
 * - 새 스프레드시트에 처음 붙여넣을 때: 아래 사용법대로 배포하면 됩니다.
 *
 * 사용법
 * 1. Google 스프레드시트를 연다.
 * 2. [확장 프로그램 → Apps Script]를 열고, 기본 코드를 모두 지운 뒤 이 파일(Code.gs)을 붙여넣고 저장한다.
 * 3. [배포 → 새 배포] → 웹 앱 → 실행: ‘나’ / 액세스 권한: ‘모든 사람’ → [배포].
 * 4. 나오는 웹 앱 URL(https://script.google.com/macros/s/…/exec)을 복사해,
 *    index.html 의  const APPS_SCRIPT_URL = "";  안에 붙여넣고 저장(커밋)하면 끝!
 *
 * 설계 원칙
 * - doPost: JSON을 받아 설문 번호별 시트 탭에 한 줄씩 누적 저장(탭·헤더 자동 생성).
 *   문항 검토 페이지는 survey_type "7" → 탭 "7_스크리닝검토",
 *   전문가 연구참여 동의서 페이지는 survey_type "8" → 탭 "8_전문가_동의서" 에 저장된다.
 * - doGet : 파라미터가 없으면 상태 확인용 "OK"만 반환(기존과 동일).
 *   관리 조회(?action=list&tab=8_전문가_동의서 또는 ?survey_type=8)일 때만
 *   8_전문가_동의서 탭의 저장 행(참여자 서명 dataURL 포함)을 JSON으로 돌려준다.
 *   다른 탭(1~7)의 응답은 어떤 경우에도 외부로 조회되지 않는다.
 *   [스크립트 속성]에 LIST_KEY 를 넣어 두면 &key=LIST_KEY 값이 일치할 때만 조회를 허용한다.
 * - 시트를 여는 권한(소장님 계정)을 가진 사람만 스프레드시트에서 응답을 볼 수 있다.
 * ---------------------------------------------------------------------------
 */

// 설문 번호 → 시트 탭 이름
var SHEET_TABS = {
  "1": "1_청소년_초등",
  "2": "2_청소년_중2",
  "3": "3_학교_교육청",
  "4": "4_일시쉼터",
  "5": "5_건강특화쉼터",
  "6": "6_의료검수",
  "7": "7_스크리닝검토",
  "8": "8_전문가_동의서"
};

// 관리 조회(doGet ?action=list)로 열람을 허용하는 탭은 8_전문가_동의서 하나뿐이다.
var CONSENT_TAB = "8_전문가_동의서";

// 시트에 바인딩된 스크립트([확장 프로그램 → Apps Script])로 만들면 그대로 두세요(빈 문자열).
// 독립형 스크립트로 만들었다면 여기에 스프레드시트 ID를 넣으세요.
var SPREADSHEET_ID = "";

// 모든 탭 왼쪽에 공통으로 붙는 관리 열
var META_HEADERS = [
  "제출시각(응답기기)",
  "접수시각(서버)",
  "설문번호",
  "설문명",
  "제출ID",
  "응답언어",
  "쪽 주소"
];

var HEADER_BG = "#173f5f";
var HEADER_FG = "#ffffff";

// 바뀐 저장 열 이름 — 예전 이름으로 만들어진 시트 헤더는 새 열을 추가하지 않고 제자리에서 이름만 바꾼다.
// (2026-12-20: ③ AI 보조처리 동의가 선택 → 필수로 변경)
// (2026-12-21: 동의서 참여자 정보를 ‘소속·직군’ 하나 → ‘소속’·‘직위’·‘연락처’로 분리)
var LEGACY_HEADER_RENAMES = {
  "동의_3_AI보조처리_선택": "동의_3_AI보조처리_필수",
  "소속·직군": "소속"
};

/**
 * 시트 웹앱의 접속 확인 및 관리 조회.
 *  - 파라미터 없음 → "OK" (기존과 동일)
 *  - ?action=list&tab=8_전문가_동의서 / ?action=list&tab=8 / ?survey_type=8 / ?action=list
 *      → 8_전문가_동의서 탭의 저장 행을 { ok, tab, count, headers, rows:[{헤더:값}] } JSON으로 반환
 *  - 다른 탭 조회는 거부한다(1~7 탭 응답은 조회 불가).
 *  - [스크립트 속성] LIST_KEY 가 있으면 key 파라미터가 일치해야 한다.
 */
function doGet(e) {
  var p = (e && e.parameter) || {};
  var action = String(p.action || "");
  var tabParam = String(p.tab == null ? "" : p.tab);
  var stParam = String(p.survey_type == null ? "" : p.survey_type);
  var wantsList = (action === "list") || (stParam === "8") || (tabParam !== "");
  if (!wantsList) {
    return ContentService.createTextOutput("OK").setMimeType(ContentService.MimeType.TEXT);
  }
  try {
    var tabName = null;
    if (tabParam) {
      if (tabParam === "8" || tabParam === CONSENT_TAB) tabName = CONSENT_TAB;
      else throw new Error("조회는 8_전문가_동의서 탭만 지원합니다: " + tabParam);
    } else if (stParam === "8") {
      tabName = CONSENT_TAB;
    } else if (action === "list") {
      tabName = CONSENT_TAB;
    } else {
      throw new Error("조회할 탭을 지정하세요(tab=8_전문가_동의서 또는 survey_type=8).");
    }
    var needKey = getListKey_();
    if (needKey && String(p.key || "") !== needKey) {
      throw new Error("조회 키(key)가 필요합니다.");
    }
    return jsonOut_(readTab_(tabName));
  } catch (err) {
    console.error(err);
    return jsonOut_({ ok: false, error: String(err && err.message ? err.message : err) });
  }
}

/** 8_전문가_동의서 탭의 저장 행을 헤더 이름 기준 객체 배열로 읽는다. */
function readTab_(tabName) {
  var ss = getSpreadsheet_();
  var sheet = ss.getSheetByName(tabName);
  if (!sheet) return { ok: true, tab: tabName, count: 0, headers: [], rows: [] };
  var lastRow = sheet.getLastRow();
  var lastCol = sheet.getLastColumn();
  if (lastRow < 1 || lastCol < 1) return { ok: true, tab: tabName, count: 0, headers: [], rows: [] };
  var values = sheet.getRange(1, 1, lastRow, lastCol).getValues();
  var headers = values[0].map(function (v) { return String(v); });
  var rows = [];
  for (var r = 1; r < values.length; r++) {
    var obj = {};
    var any = false;
    for (var c = 0; c < headers.length; c++) {
      var h = headers[c];
      if (!h) continue;
      var v = values[r][c];
      if (v instanceof Date) v = Utilities.formatDate(v, "Asia/Seoul", "yyyy-MM-dd HH:mm:ss");
      obj[h] = v;
      if (String(v) !== "") any = true;
    }
    if (any) rows.push(obj);
  }
  return { ok: true, tab: tabName, count: rows.length, headers: headers, rows: rows };
}

/** [스크립트 속성] LIST_KEY — 비어 있으면 키 없이 조회 허용(기존 동작). */
function getListKey_() {
  try {
    if (typeof PropertiesService === "undefined") return "";
    var sp = PropertiesService.getScriptProperties();
    return sp ? String(sp.getProperty("LIST_KEY") || "") : "";
  } catch (err) {
    return "";
  }
}

function jsonOut_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

/** 웹 페이지에서 보낸 응답 1건을 받아 해당 설문 탭에 한 줄로 추가한다. */
function doPost(e) {
  try {
    var data = parsePayload_(e);
    var surveyNo = String(data.survey_type == null ? "" : data.survey_type);
    var tabName = SHEET_TABS[surveyNo];
    if (!tabName) throw new Error("알 수 없는 설문 번호: " + surveyNo);

    var columns = Array.isArray(data.columns) ? data.columns : [];
    if (!columns.length) throw new Error("문항 정의(columns)가 비어 있습니다.");
    var answers = (data.answers && typeof data.answers === "object") ? data.answers : {};

    var lock = LockService.getScriptLock();
    lock.waitLock(30000);
    try {
      var ss = getSpreadsheet_();
      var sheet = ss.getSheetByName(tabName) || ss.insertSheet(tabName);
      ensureHeader_(sheet, columns);

      var lastCol = sheet.getLastColumn();
      var headers = sheet.getRange(1, 1, 1, lastCol).getValues()[0].map(function (v) { return String(v); });
      var colIndex = {};
      for (var i = 0; i < headers.length; i++) colIndex[headers[i]] = i;

      var row = new Array(headers.length);
      for (var k = 0; k < row.length; k++) row[k] = "";

      row[colIndex[META_HEADERS[0]]] = data.submitted_at || "";
      row[colIndex[META_HEADERS[1]]] = Utilities.formatDate(new Date(), "Asia/Seoul", "yyyy-MM-dd HH:mm:ss");
      row[colIndex[META_HEADERS[2]]] = surveyNo;
      row[colIndex[META_HEADERS[3]]] = data.survey_title || tabName;
      row[colIndex[META_HEADERS[4]]] = data.submission_id || "";
      row[colIndex[META_HEADERS[5]]] = data.locale || "";
      row[colIndex[META_HEADERS[6]]] = data.page_url || "";

      for (var c = 0; c < columns.length; c++) {
        var label = String(columns[c].label);
        var idx = colIndex[label];
        if (idx === undefined) continue;
        var v = answers[columns[c].id];
        if (v === undefined || v === null) continue;
        row[idx] = safeCell_(String(v));
      }

      sheet.appendRow(row);
    } finally {
      lock.releaseLock();
    }
    return ContentService.createTextOutput("OK").setMimeType(ContentService.MimeType.TEXT);
  } catch (err) {
    console.error(err);
    return ContentService
      .createTextOutput(JSON.stringify({ ok: false, error: String(err && err.message ? err.message : err) }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}

/* ------------------------------------------------------------------ */
/* 내부 도우미                                                         */
/* ------------------------------------------------------------------ */

function getSpreadsheet_() {
  if (SPREADSHEET_ID) return SpreadsheetApp.openById(SPREADSHEET_ID);
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  if (!ss) {
    throw new Error("스프레드시트를 찾을 수 없습니다. 시트의 [확장 프로그램 → Apps Script]로 연 스크립트인지 확인하세요.");
  }
  return ss;
}

function parsePayload_(e) {
  if (!e) throw new Error("요청 내용이 없습니다.");
  var raw = "";
  if (e.postData && e.postData.contents) {
    raw = e.postData.contents;
  } else if (e.parameter && e.parameter.payload) {
    raw = e.parameter.payload;
  }
  if (!raw) throw new Error("payload가 비어 있습니다.");
  return JSON.parse(raw);
}

/**
 * 시트 첫 줄(헤더)이 없으면 관리 열 + 문항 열로 새로 만들고,
 * 이미 있으면 빠진 문항 열만 오른쪽 끝에 이어 붙인다.
 */
function ensureHeader_(sheet, columns) {
  var lastRow = sheet.getLastRow();
  var lastCol = sheet.getLastColumn();
  var existing = [];
  if (lastRow >= 1 && lastCol >= 1) {
    existing = sheet.getRange(1, 1, 1, lastCol).getValues()[0].map(function (v) { return String(v); });
  }

  if (!existing.length || !existing[0]) {
    var fresh = META_HEADERS.concat(columns.map(function (c) { return String(c.label); }));
    sheet.getRange(1, 1, 1, fresh.length).setValues([fresh]);
    styleHeader_(sheet.getRange(1, 1, 1, fresh.length));
    sheet.setFrozenRows(1);
    sheet.setFrozenColumns(1);
    return;
  }

  // 예전 이름으로 저장된 헤더가 있으면 새 이름으로 제자리 변경한다(열 추가·중복 방지).
  for (var r = 0; r < existing.length; r++) {
    var to = LEGACY_HEADER_RENAMES[existing[r]];
    if (to && existing.indexOf(to) < 0) {
      sheet.getRange(1, r + 1, 1, 1).setValues([[to]]);
      existing[r] = to;
    }
  }

  // 관리 열이 빠져 있다면(헤더를 임의로 고친 경우) 오른쪽에라도 관리 열을 확보한다.
  var missingMeta = META_HEADERS.filter(function (h) { return existing.indexOf(h) < 0; });
  var missingCols = columns
    .map(function (c) { return String(c.label); })
    .filter(function (l) { return existing.indexOf(l) < 0; });
  var add = missingMeta.concat(missingCols);
  if (add.length) {
    var start = existing.length + 1;
    sheet.getRange(1, start, 1, add.length).setValues([add]);
    styleHeader_(sheet.getRange(1, start, 1, add.length));
  }
}

function styleHeader_(range) {
  range.setFontWeight("bold").setBackground(HEADER_BG).setFontColor(HEADER_FG);
}

/**
 * 스프레드시트 수식 인젝션 방지:
 * 응답이 =, +, -, @ 로 시작하면 문자열로 고정되도록 앞에 작은따옴표(')를 붙인다.
 * (시트 화면에는 따옴표가 보이지 않고 글자 그대로 표시된다.)
 */
function safeCell_(s) {
  var t = String(s);
  if (/^[=+\-@]/.test(t)) return "'" + t;
  return t;
}

/**
 * (선택) 에디터에서 한 번 실행해 시트 저장을 시험해 볼 수 있는 함수.
 * [실행] → testInsert 를 선택하면 "7_스크리닝검토" 탭에 "TEST" 행이 하나 추가된다. 확인 후 지우면 된다.
 */
function testInsert() {
  var payload = {
    survey_type: "7",
    survey_title: "건강 스크리닝 문항 검토 — 1차 문진표(2018)·2차 문진표(2018)·3차 약식 스크리닝(2026 포텐)",
    submission_id: "TEST-" + Date.now(),
    submitted_at: Utilities.formatDate(new Date(), "Asia/Seoul", "yyyy-MM-dd HH:mm:ss"),
    locale: "ko-KR",
    page_url: "test",
    columns: [
      { id: "reviewer_role", label: "검토자_직군" },
      { id: "review_experience", label: "문진표_사용경험" },
      { id: "t1a_1", label: "1차 문진표(2018) 1 판정" },
      { id: "t1a_1__c", label: "1차 문진표(2018) 1 의견" },
      { id: "t3a_1", label: "3차 약식 스크리닝(2026 포텐) 1 판정" },
      { id: "t3a_1__c", label: "3차 약식 스크리닝(2026 포텐) 1 의견" },
      { id: "summary_changes", label: "수정·삭제_제안_요약" },
      { id: "respondent_phone_last4", label: "작성자_휴대전화_뒷자리" }
    ],
    answers: {
      reviewer_role: "의료진(의사, 한의사, 치과, 간호사, 약사 등)",
      review_experience: "처음 봄(모름)",
      t1a_1: "수정 필요",
      t1a_1__c: "테스트 의견",
      t3a_1: "유지(적절)",
      t3a_1__c: "",
      summary_changes: "1차 문진표(2018) 1(수정 필요)",
      respondent_phone_last4: "1234"
    }
  };
  var res = doPost({ postData: { contents: JSON.stringify(payload) } });
  Logger.log(res.getContent());
}

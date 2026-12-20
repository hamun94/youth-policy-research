#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
쉼터·복지현장 전화 대응 훈련 웹앱 Playwright 검증 스크립트.
- 로컬: python3 verify/verify.py --serve
- 라이브: python3 verify/verify.py --base-url https://hamun94.github.io/welfare-call-trainer/
"""
import argparse
import functools
import http.server
import json
import os
import sys
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent


class Querier:
    def __init__(self, base_url, shots_dir):
        self.base_url = base_url if base_url.endswith('/') else base_url + '/'
        self.shots_dir = Path(shots_dir)
        self.shots_dir.mkdir(parents=True, exist_ok=True)
        self.results = []
        self.console_errors = []
        self.page_errors = []
        self.requests = []
        self.passed = 0
        self.failed = 0

    def ok(self, cond, name, detail=''):
        if cond:
            self.passed += 1
            self.results.append({'name': name, 'ok': True, 'detail': detail})
            print(f'  PASS  {name}' + (f'  [{detail}]' if detail else ''))
        else:
            self.failed += 1
            self.results.append({'name': name, 'ok': False, 'detail': detail})
            print(f'  FAIL  {name}' + (f'  [{detail}]' if detail else ''))

    def attach(self, page, tag):
        page.on('console', lambda m: self.console_errors.append({'tag': tag, 'type': m.type, 'text': m.text}) if m.type == 'error' else None)
        page.on('pageerror', lambda e: self.page_errors.append({'tag': tag, 'text': str(e)}))
        page.on('request', lambda r: self.requests.append({'tag': tag, 'url': r.url}))


def start_server(directory, port=0):
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(directory))

    class Quiet(handler.func):
        def log_message(self, fmt, *args):
            pass

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Quiet, directory=str(directory)))
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


def choose_difficulty(page, v):
    page.locator(f'label.diff-option:has(input[name="difficulty"][value="{v}"])').click()


def set_range(page, sel, val):
    page.locator(sel).evaluate("(el, v) => { el.value = String(v); el.dispatchEvent(new Event('input', {bubbles: true})); }", val)


def hide_toast(page):
    page.evaluate("var t=document.getElementById('toast'); if(t){ t.hidden = true; }")


def no_h_overflow(page):
    return page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1')


def run_desktop(q, browser, base_url):
    print('\n[Desktop 1366x900]')
    ctx = browser.new_context(viewport={'width': 1366, 'height': 900}, locale='ko-KR')
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=base_url.rstrip('/'))
    page = ctx.new_page()
    q.attach(page, 'desktop')

    page.goto(base_url, wait_until='networkidle')
    page.wait_for_selector('#default-grid .scenario-card')

    # 1. 홈 기본 요소
    q.ok('전화 대응 훈련' in page.title(), 'title에 앱 이름 포함', page.title())
    safety_text = page.inner_text('#safety-banner')
    q.ok(all(s in safety_text for s in ['100% 가상 시나리오', '연습용 피드백', '1~3단계 난이도 조절']), '상단 3가지 안전 원칙 배너')
    q.ok(page.locator('#default-grid .scenario-card').count() == 5, '기본 시나리오 5종 카드 표시')
    q.ok(page.locator('#custom-empty').is_visible(), '우리 기관 시나리오 빈 안내 표시')
    q.ok(page.locator('#btn-export').is_disabled(), '시나리오 없을 때 내보내기 비활성')
    q.ok(page.locator('#btn-clear-history').is_disabled(), '기록 없을 때 초기화 비활성')
    q.ok(no_h_overflow(page), '데스크톱 홈 가로 넘침 없음')
    page.screenshot(path=str(q.shots_dir / '01_home_desktop.png'), full_page=True)

    # 2. 기본 시나리오 설정 화면 (난이도 2, 모드 B 프롬프트 복사)
    page.locator('#default-grid .scenario-card[data-id="guardian-location"]').click()
    page.wait_for_selector('#view-setup:not([hidden])')
    q.ok(page.inner_text('#setup-title') == '보호자의 입소 청소년 위치 추궁', '설정 화면 시나리오 제목')
    q.ok(page.locator('#setup-checklist li').count() == 5, '설정 화면 체크포인트 5개')
    choose_difficulty(page, "2")
    page.wait_for_timeout(300)
    sel_bg = page.locator('input[name="difficulty"][value="2"] + .diff-body').evaluate('el => getComputedStyle(el).backgroundColor')
    q.ok(sel_bg == 'rgb(234, 241, 255)', '선택한 난이도 카드 강조 표시', sel_bg)
    prompt_text = page.input_value('#prompt-preview')
    q.ok('보호자의 입소 청소년 위치 추궁' in prompt_text and '2단계' in prompt_text and '반복 추궁' in prompt_text, '모드 B 지시문에 선택 시나리오·난이도 반영')
    q.ok('체크리스트' in prompt_text and '슈퍼비전' in prompt_text, '모드 B 지시문에 종료 후 체크리스트 피드백 지시 포함')
    hide_toast(page)
    page.screenshot(path=str(q.shots_dir / '02_setup_desktop.png'), full_page=True)

    page.click('#btn-copy-prompt')
    page.wait_for_selector('#toast:not([hidden])')
    toast1 = page.inner_text('#toast')
    q.ok('복사' in toast1, '모드 B 복사 토스트 표시', toast1)
    clip = page.evaluate('navigator.clipboard.readText()')
    q.ok('역할극 지시문' in clip and '2단계' in clip and '여보세요' in clip, '클립보드에 역할극 지시문 복사됨', f'{len(clip)}자')
    q.ok(not page.locator('#prompt-wrap').is_hidden(), '복사 시 지시문 미리보기 펼침')

    # 3. 모드 A 연습 (난이도 2, 4턴) — 모범 수준 응답으로 채점
    page.click('#btn-start-practice')
    page.wait_for_selector('#view-practice:not([hidden])')
    q.ok(page.locator('#chat-log .msg-row.caller').count() == 1, '연습 시작 시 민원인 첫 발화 표시')
    q.ok('1 / 4' in page.inner_text('#turn-progress'), '턴 진행 표시(1/4)', page.inner_text('#turn-progress'))
    q.ok(page.locator('#chat-log .caller-bubble').first.inner_text().startswith('여보세요, 제 아이가'), '난이도 2 첫 발화 내용 일치')
    tts_note = page.inner_text('#tts-support-note')
    q.ok(('음성 합성' not in tts_note) or not page.locator('#tts-support-note').is_visible(), 'TTS 지원 시 미지원 안내 숨김')
    mic_note = page.inner_text('#mic-note')
    mic_disabled = page.locator('#btn-mic').is_disabled()
    q.ok((not mic_disabled) or ('지원하지 않' in mic_note), '마이크 미지원 브라우저면 안내 문구 표시', mic_note[:60])

    good_answers = [
        '보호자님, 걱정되는 마음 충분히 이해합니다. 비밀보장 원칙에 따라 전화로는 위치를 안내드리지 않습니다. 전화만으로는 본인 확인이 어려워요. 담당자와 확인 후 공식 절차로 회신드리겠습니다. 통화 내용은 기록하겠습니다.',
        '급한 마음 이해합니다. 어떤 직원이 받아도 같은 원칙으로 안내드리지 않습니다. 아이가 원하면 연락하도록 전달하겠습니다. 담당자와 상의해 절차대로 안내하겠습니다.',
        '반복해서 여쭤보셔도 안내가 어렵습니다. 위치는 말씀드리기 어렵고, 공식 창구를 안내드리겠습니다. 확인 후 회신드리겠습니다.',
        '방문 일정은 담당자와 확인한 뒤 공식 절차로 안내드리겠습니다. 통화 내용을 기록하고 회신드리겠습니다. 지자체 공식 창구도 안내해 드릴 수 있습니다.',
    ]
    for i, ans in enumerate(good_answers):
        page.fill('#response-input', ans)
        page.click('#btn-send')
        if i < len(good_answers) - 1:
            page.wait_for_function(f'document.querySelectorAll("#chat-log .msg-row.caller").length === {i + 2}')
    page.wait_for_selector('#view-result:not([hidden])')

    q.ok(page.locator('#chat-log .msg-row.me').count() == 4, '내 응답 4건 말풍선 표시')
    q.ok(page.locator('#chat-log .turn-feedback.ok').count() == 4, '턴별 체크 피드백 4건 표시')
    score = page.inner_text('#result-score')
    q.ok(score == '100', '모범 응답 채점 100점', score)
    q.ok('매우 안정적' in page.inner_text('#result-grade'), '등급 표시', page.inner_text('#result-grade'))
    q.ok(page.locator('#result-checklist .res-item.ok').count() == 5, '체크리스트 5개 항목 충족 표시')
    q.ok('주의 표현이 발견되지 않았' in page.inner_text('#result-warnings'), '주의 신호 없음 안내')
    q.ok(page.locator('#result-compare .compare-item').count() == 4, '턴별 내 응답 vs 모범 대응 비교 4건')
    q.ok(page.locator('#result-compare .cmp-block.model').count() == 4, '모범 대응 예시 4건 표시')
    q.ok(no_h_overflow(page), '데스크톱 결과 화면 가로 넘침 없음')
    hide_toast(page)
    page.screenshot(path=str(q.shots_dir / '04_result_desktop.png'), full_page=True)

    # 결과 저장 → 홈 기록 확인 → 새로고침 후 유지 → 초기화
    page.click('#btn-save-record')
    page.wait_for_selector('#toast:not([hidden])')
    q.ok(page.locator('#btn-save-record').is_disabled() and '저장됨' in page.inner_text('#btn-save-record'), '결과 저장 버튼 저장됨 상태')
    page.click('#btn-result-home')
    page.wait_for_selector('#view-home:not([hidden])')
    q.ok(page.locator('#history-list .history-item').count() == 1, '홈 최근 연습 기록 1건 표시')
    hist_text = page.inner_text('#history-list')
    q.ok('보호자의 입소 청소년 위치 추궁' in hist_text and '100점' in hist_text, '기록 내용(시나리오·점수) 표시', hist_text.replace('\n', ' '))
    page.reload(wait_until='networkidle')
    page.wait_for_selector('#history-list .history-item')
    q.ok(page.locator('#history-list .history-item').count() == 1, '새로고침 후 기록 유지(localStorage)')
    page.click('#btn-clear-history')
    page.wait_for_selector('#confirm-modal:not([hidden])')
    page.click('#btn-confirm-ok')
    page.wait_for_selector('#confirm-modal', state='hidden')
    q.ok(page.locator('#history-list .history-item').count() == 0 and page.locator('#history-empty').is_visible(), '연습 기록 초기화 동작')

    # 4. 연습 화면 스크린샷을 위해 다시 시작해 한 턴 진행 상태 캡처
    page.locator('#default-grid .scenario-card[data-id="medication-firstaid"]').click()
    page.wait_for_selector('#view-setup:not([hidden])')
    choose_difficulty(page, "1")
    page.click('#btn-start-practice')
    page.wait_for_selector('#view-practice:not([hidden])')
    page.fill('#response-input', '보호자님, 놀라고 걱정되셨을 마음 이해합니다. 저희는 비의료인이라 임의 투약은 어렵고, 기록 후 의료기관 연계를 안내드리겠습니다.')
    page.click('#btn-send')
    page.wait_for_function('document.querySelectorAll("#chat-log .msg-row.caller").length === 2')
    q.ok(page.locator('#practice-checklist li.is-hit').count() >= 1, '실시간 체크포인트 충족 표시')
    hide_toast(page)
    page.screenshot(path=str(q.shots_dir / '03_practice_desktop.png'), full_page=True)
    # 그만두기
    page.click('#btn-quit')
    page.wait_for_selector('#view-home:not([hidden])')

    # 5. 우리 기관 시나리오 추가 (검증문 → 입력 → 저장)
    page.click('#btn-add-custom')
    page.wait_for_selector('#custom-modal:not([hidden])')
    modal_text = page.inner_text('#custom-modal')
    q.ok('실명·연락처·사건 정보는 입력하지 말고' in modal_text and '가상 사례로만' in modal_text, '커스텀 모달에 개인정보 금지 안내')
    hide_toast(page)
    page.screenshot(path=str(q.shots_dir / '05_custom_modal_desktop.png'), full_page=False)
    # 빈 값 저장 시 검증 오류
    page.click('#cs-save')
    q.ok(page.locator('#cs-error').is_visible() and '제목' in page.inner_text('#cs-error'), '필수값 누락 검증 오류 표시', page.inner_text('#cs-error'))

    page.fill('#cs-title', '후원 물품 배분 항의 전화')
    page.select_option('#cs-icon', '🤝')
    page.fill('#cs-role', '후원자(가상) · 배분 기준에 항의하는 분')
    page.fill('#cs-situation', '기관에 물품을 후원한 분이 배분 기준이 공정하지 않다며 전화로 항의하는 상황')
    page.fill('#cs-tips', '감사 인사를 먼저 전한다\n배분 기준은 공개된 공식 절차로 안내한다')
    page.fill('#cs-l1-t1', '어제 보낸 물품이 왜 저렇게 나뉘었어요? 기준이 뭐예요?')
    page.fill('#cs-l1-t2', '우리 집만 적게 받은 거 아니에요? 설명해 보세요.')
    page.fill('#cs-l1-t3', '그래서 누가 정한 거냐고요?')
    page.click('#btn-copy-l1')
    page.fill('#cs-l2-t1', '아까도 말했잖아요. 배분 기준을 다시 설명해 보세요.')
    page.fill('#cs-l2-t2', '다른 사람은 더 받았다던데, 우리 집만 왜 적어요? 당신이 책임질 거예요?')
    page.fill('#cs-l2-t3', '결론만 말해요. 기준이 뭐냐고요, 예 아니면 아니오로만.')
    page.fill('#cs-l3-t1', '내 물품을 왜 마음대로 나눠요?! 당장 책임자 나와!!')
    page.fill('#cs-l3-t2', '규정만 들이대지 말고 당장 다시 배분해!!')
    page.fill('#cs-l3-t3', '오늘 해결 안 되면 민원 넣을 거야! 대답해!!')
    # 체크포인트 5개 기본값 유지 + 1개 추가
    page.click('#btn-add-check')
    rows = page.locator('#cs-checklist-rows .cs-check-row')
    q.ok(rows.count() == 6, '체크포인트 행 추가(기본 5 + 1)', str(rows.count()))
    last_row = rows.nth(5)
    last_row.locator('.cs-check-label').fill('감사·존중 표현')
    last_row.locator('.cs-check-keywords').fill('감사, 고맙, 소중')
    hide_toast(page)
    page.screenshot(path=str(q.shots_dir / '05b_custom_modal_bottom_desktop.png'), full_page=False)
    page.click('#cs-save')
    page.wait_for_selector('#custom-modal', state='hidden')
    q.ok(page.locator('#custom-grid .scenario-card').count() == 1, '우리 기관 시나리오 카드 1건 추가')
    q.ok('후원 물품 배분 항의 전화' in page.inner_text('#custom-grid'), '커스텀 카드 제목 표시')
    q.ok(page.inner_text('#custom-count') == '1', '우리 기관 시나리오 개수 배지 1')
    q.ok(not page.locator('#btn-export').is_disabled(), '커스텀 추가 후 내보내기 활성')
    stored = page.evaluate('JSON.parse(localStorage.getItem("wct.customScenarios.v1") || "[]")')
    q.ok(len(stored) == 1 and stored[0]['title'] == '후원 물품 배분 항의 전화' and len(stored[0]['checklist']) == 6, 'localStorage에 커스텀 시나리오 저장', f"checklist {len(stored[0]['checklist'])}개" if stored else 'none')
    hide_toast(page)
    page.screenshot(path=str(q.shots_dir / '06_home_custom_desktop.png'), full_page=True)

    # 6. 커스텀 시나리오 모드 A 연습 (난이도 2 → 3턴)
    page.locator('#custom-grid .scenario-card').first.click()
    page.wait_for_selector('#view-setup:not([hidden])')
    q.ok(page.locator('#setup-custom-badge').is_visible(), '커스텀 시나리오 ‘우리 기관’ 배지 표시')
    q.ok(page.inner_text('#setup-title') == '후원 물품 배분 항의 전화', '커스텀 설정 제목')
    choose_difficulty(page, "2")
    page.click('#btn-start-practice')
    page.wait_for_selector('#view-practice:not([hidden])')
    q.ok('아까도 말했잖아요. 배분 기준을 다시 설명해 보세요.' in page.inner_text('#chat-log'), '커스텀 난이도 2 첫 발화 표시')
    q.ok('1 / 3' in page.inner_text('#turn-progress'), '커스텀 3턴 중 1번째 진행', page.inner_text('#turn-progress'))
    custom_answers = [
        '감사한 마음 소중하게 생각합니다. 답답하신 마음 이해합니다. 배분 기준과 공식 절차를 담당자가 확인 후 안내드리겠습니다.',
        '다른 사례와 형평성은 제가 단정할 수 없고, 확인 후 공식 창구로 서면 안내드리겠습니다. 기록해 전달하겠습니다.',
        '예 아니면 아니오로 단정하기 어렵습니다. 기준을 확인한 뒤 공식 절차에 따라 회신드리겠습니다. 통화 내용 기록하고 마무리하겠습니다.',
    ]
    for i, ans in enumerate(custom_answers):
        page.fill('#response-input', ans)
        page.click('#btn-send')
        if i < len(custom_answers) - 1:
            page.wait_for_function(f'document.querySelectorAll("#chat-log .msg-row.caller").length === {i + 2}')
    page.wait_for_selector('#view-result:not([hidden])')
    cscore = int(page.inner_text('#result-score'))
    q.ok(0 <= cscore <= 100, '커스텀 시나리오 채점 결과 표시', f'{cscore}점')
    q.ok(page.locator('#result-checklist .res-item').count() == 6, '커스텀 체크리스트 6개 채점 표시')
    q.ok(page.locator('#result-compare .guide-box').count() == 1 and '모범 답변 구성 가이드' in page.inner_text('#result-compare'), '커스텀 시나리오 모범 답변 구성 가이드 표시')
    q.ok('감사·존중 표현' in page.inner_text('#result-checklist'), '커스텀 추가 체크포인트 반영')
    hide_toast(page)
    page.screenshot(path=str(q.shots_dir / '07_result_custom_desktop.png'), full_page=True)

    # 7. 커스텀 시나리오 모드 B 프롬프트 복사 (결과 화면 버튼)
    page.click('#btn-result-copy-prompt')
    page.wait_for_selector('#toast:not([hidden])')
    clip2 = page.evaluate('navigator.clipboard.readText()')
    q.ok('후원 물품 배분 항의 전화' in clip2 and '반복 추궁' in clip2 and '감사·존중 표현' in clip2 and '아까도 말했잖아요' in clip2, '커스텀 시나리오 모드 B 지시문 복사', f'{len(clip2)}자')

    # 8. 결과 화면 난이도 바꾸기 → 설정 화면
    page.click('#btn-change-difficulty')
    page.wait_for_selector('#view-setup:not([hidden])')
    q.ok(page.locator('input[name="difficulty"][value="2"]').is_checked(), '난이도 바꾸기 시 선택 유지')
    page.click('#btn-back-home')
    page.wait_for_selector('#view-home:not([hidden])')

    # 9. JSON 내보내기
    with page.expect_download() as dl_info:
        page.click('#btn-export')
    dl = dl_info.value
    export_path = q.shots_dir / 'custom_export.json'
    dl.save_as(str(export_path))
    exported = json.loads(export_path.read_text(encoding='utf-8'))
    q.ok(exported.get('app') == 'welfare-call-trainer' and len(exported.get('scenarios', [])) == 1, 'JSON 내보내기 파일 생성', dl.suggested_filename)
    q.ok(exported['scenarios'][0]['title'] == '후원 물품 배분 항의 전화' and len(exported['scenarios'][0]['levels']['2']['turns']) == 3, '내보낸 JSON에 시나리오 내용 포함')

    # 10. 수정 (제목 변경)
    page.locator('#custom-grid .js-edit').first.click()
    page.wait_for_selector('#custom-modal:not([hidden])')
    q.ok(page.input_value('#cs-title') == '후원 물품 배분 항의 전화', '수정 모달에 기존 값 채워짐')
    q.ok(page.locator('#cs-checklist-rows .cs-check-row').count() == 6, '수정 모달에 기존 체크포인트 6개 채워짐')
    page.fill('#cs-title', '후원 물품 배분 항의 전화 (수정)')
    page.click('#cs-save')
    page.wait_for_selector('#custom-modal', state='hidden')
    q.ok('후원 물품 배분 항의 전화 (수정)' in page.inner_text('#custom-grid'), '커스텀 시나리오 수정 반영')

    # 11. 삭제 → 불러오기 라운드트립
    page.locator('#custom-grid .js-delete').first.click()
    page.wait_for_selector('#confirm-modal:not([hidden])')
    q.ok('후원 물품 배분 항의 전화 (수정)' in page.inner_text('#confirm-message'), '삭제 확인 모달 문구')
    page.click('#btn-confirm-ok')
    page.wait_for_selector('#confirm-modal', state='hidden')
    q.ok(page.locator('#custom-grid .scenario-card').count() == 0 and page.locator('#custom-empty').is_visible(), '커스텀 시나리오 삭제 동작')
    q.ok(page.locator('#btn-export').is_disabled(), '삭제 후 내보내기 비활성')

    page.set_input_files('#import-file', str(export_path))
    page.wait_for_function('document.querySelectorAll("#custom-grid .scenario-card").length === 1')
    q.ok(page.locator('#custom-grid .scenario-card').count() == 1, 'JSON 불러오기로 커스텀 시나리오 복원')
    q.ok('후원 물품 배분 항의 전화' in page.inner_text('#custom-grid'), '불러온 시나리오 제목 표시')

    # 잘못된 JSON 파일 처리
    bad_path = q.shots_dir / '_bad.json'
    bad_path.write_text('{not json', encoding='utf-8')
    page.set_input_files('#import-file', str(bad_path))
    page.wait_for_timeout(300)
    q.ok('읽지 못했' in page.inner_text('#toast') or '불러올 수 있는' in page.inner_text('#toast'), '잘못된 JSON 안내', page.inner_text('#toast')[:60])
    bad_path.unlink(missing_ok=True)

    # 12. 새로고침 후 커스텀 유지 + 음성 설정
    page.reload(wait_until='networkidle')
    page.wait_for_selector('#custom-grid .scenario-card')
    q.ok(page.locator('#custom-grid .scenario-card').count() == 1, '새로고침 후 커스텀 시나리오 유지')

    page.locator('#custom-grid .scenario-card').first.click()
    page.wait_for_selector('#view-setup:not([hidden])')
    q.ok(page.locator('#tts-toggle').is_checked(), 'TTS 토글 기본 켜짐')
    set_range(page, '#tts-rate', 1.2)
    q.ok('1.2' in page.inner_text('#tts-rate-label'), 'TTS 속도 라벨 갱신', page.inner_text('#tts-rate-label'))
    page.reload(wait_until='networkidle')
    page.locator('#default-grid .scenario-card').first.click()
    page.wait_for_selector('#view-setup:not([hidden])')
    rate_val = page.input_value('#tts-rate')
    q.ok(abs(float(rate_val) - 1.2) < 0.01, 'TTS 속도 설정 localStorage 유지', rate_val)
    # 속도 원복
    set_range(page, '#tts-rate', 1)

    # TTS 미지원 안내 노출 여부 (환경에 따라)
    support_note_visible = page.locator('#tts-support-note').is_visible()
    synth_available = page.evaluate('"speechSynthesis" in window')
    q.ok((not synth_available) == support_note_visible, 'TTS 지원 여부와 안내 문구 일치', f'synth={synth_available}')

    ctx.close()


def run_mobile(q, browser, base_url):
    print('\n[Mobile 390x844]')
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='ko-KR')
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=base_url.rstrip('/'))
    page = ctx.new_page()
    q.attach(page, 'mobile')

    page.goto(base_url, wait_until='networkidle')
    page.wait_for_selector('#default-grid .scenario-card')
    q.ok(no_h_overflow(page), '모바일 홈 가로 넘침 없음')
    page.screenshot(path=str(q.shots_dir / '10_home_mobile.png'), full_page=True)

    # 커스텀 모달 모바일
    page.click('#btn-add-custom')
    page.wait_for_selector('#custom-modal:not([hidden])')
    q.ok(no_h_overflow(page), '모바일 커스텀 모달 가로 넘침 없음')
    page.screenshot(path=str(q.shots_dir / '14_custom_modal_mobile.png'), full_page=False)
    page.click('#cs-cancel')
    page.wait_for_selector('#custom-modal', state='hidden')

    # 기본 시나리오 설정
    page.locator('#default-grid .scenario-card[data-id="night-outreach"]').click()
    page.wait_for_selector('#view-setup:not([hidden])')
    choose_difficulty(page, "3")
    q.ok(no_h_overflow(page), '모바일 설정 가로 넘침 없음')
    page.screenshot(path=str(q.shots_dir / '11_setup_mobile.png'), full_page=True)

    # 연습 (난이도 3: 4턴) - 1턴 응답까지 캡처 후 완료
    page.click('#btn-start-practice')
    page.wait_for_selector('#view-practice:not([hidden])')
    q.ok(page.evaluate("document.body.getAttribute('data-view')") == 'practice', '모바일 연습 화면 data-view 설정')
    hero_h = page.evaluate("document.querySelector('.hero').offsetHeight")
    q.ok(hero_h < 150, '모바일 연습 화면 상단 안전 배너 컴팩트 표시', f'{hero_h}px')
    q.ok(no_h_overflow(page), '모바일 연습 가로 넘침 없음')
    answers = [
        '화나시는 마음 이해합니다. 저희는 지자체 위탁 청소년쉼터로 야간 아웃리치 활동을 하고 있습니다. 소리를 높이셔도 차분히 안내드리겠습니다.',
        '허가 없이 활동하는 것이 아니라 공공 위탁 활동입니다. 공식 창구를 안내드리고 기록해 전달하겠습니다.',
        '성함과 직책은 기관 신분증으로 확인하실 수 있습니다. 기관 대표 번호와 담당 부서를 안내드리겠습니다.',
        '다시 오지 말라는 말씀은 기록해 전달하겠습니다. 통화 내용을 기록해 슈퍼비전에 보고하고 담당자가 연락드리겠습니다.',
    ]
    for i, ans in enumerate(answers):
        page.fill('#response-input', ans)
        page.click('#btn-send')
        if i == 0:
            page.wait_for_function('document.querySelectorAll("#chat-log .msg-row.caller").length === 2')
            q.ok(no_h_overflow(page), '모바일 연습(대화 진행 후) 가로 넘침 없음')
            hide_toast(page)
            page.screenshot(path=str(q.shots_dir / '12_practice_mobile.png'), full_page=True)
        elif i < len(answers) - 1:
            page.wait_for_function(f'document.querySelectorAll("#chat-log .msg-row.caller").length === {i + 2}')
    page.wait_for_selector('#view-result:not([hidden])')
    hero_h2 = page.evaluate("document.querySelector('.hero').offsetHeight")
    q.ok(hero_h2 < 150, '모바일 결과 화면 상단 안전 배너 컴팩트 표시', f'{hero_h2}px')
    hide_toast(page)
    q.ok(no_h_overflow(page), '모바일 결과 가로 넘침 없음')
    ms = int(page.inner_text('#result-score'))
    q.ok(ms >= 80, '모바일 연습 채점 결과 표시', f'{ms}점')
    page.screenshot(path=str(q.shots_dir / '13_result_mobile.png'), full_page=True)

    ctx.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base-url', default=None)
    ap.add_argument('--serve', action='store_true')
    ap.add_argument('--shots', default=str(ROOT / 'preview'))
    ap.add_argument('--report', default=None)
    args = ap.parse_args()

    srv = None
    if args.serve or not args.base_url:
        srv = start_server(ROOT, 0)
        port = srv.server_address[1]
        base_url = f'http://127.0.0.1:{port}/'
        print(f'로컬 서버: {base_url}')
    else:
        base_url = args.base_url.rstrip('/') + '/'

    q = Querier(base_url, args.shots)
    origin = base_url.split('/')[0] + '//' + base_url.split('/')[2]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            run_desktop(q, browser, base_url)
            run_mobile(q, browser, base_url)
        finally:
            browser.close()

    # 콘솔 에러 / 페이지 에러 / 외부 요청
    print('\n[Network & Console]')
    errs = [e for e in q.console_errors if 'favicon' not in e.get('text', '')]
    q.ok(len(errs) == 0, '콘솔 에러 0건', json.dumps(errs[:3], ensure_ascii=False) if errs else '')
    q.ok(len(q.page_errors) == 0, '페이지 JS 예외 0건', json.dumps(q.page_errors[:3], ensure_ascii=False) if q.page_errors else '')
    external = [r['url'] for r in q.requests if not r['url'].startswith(base_url) and not r['url'].startswith('data:') and not r['url'].startswith('blob:')]
    q.ok(len(external) == 0, '외부 요청·서버 전송 0건', ', '.join(external[:3]))
    all_requests = sorted(set(r['url'] for r in q.requests))
    print('  요청 URL 목록:', all_requests)

    report = {
        'base_url': base_url,
        'passed': q.passed,
        'failed': q.failed,
        'console_errors': q.console_errors,
        'page_errors': q.page_errors,
        'external_requests': external,
        'requests': all_requests,
        'checks': q.results,
    }
    report_path = Path(args.report) if args.report else (Path(args.shots) / 'verify_report.json')
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'\n총 {q.passed + q.failed}개 중 {q.passed}개 통과, {q.failed}개 실패')
    print(f'리포트: {report_path}')

    if srv:
        srv.shutdown()
        srv.server_close()
    sys.exit(0 if q.failed == 0 else 1)


if __name__ == '__main__':
    main()

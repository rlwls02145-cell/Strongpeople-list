/**
 * (주)강한사람들 시트 → GitHub Actions 자동 실행 스크립트
 *
 * ① 시트 2종 + 레퍼런스(선택) → sync-sheets : 카페리스트·언론사 값이 바뀌면 웹 데이터를 다시 만든다
 *   - 강한사람들_카페리스트 : 1xXx0xDj4ri0iQXWkO5F6FxmNpOzcugdpw23aRFnbLpE
 *   - 강한사람들_언론사     : 1A3J-Kbp4Z2j4ImcpKTsHrp0Gs3JmL8BNmAENPCuzZpA
 *   - 레퍼런스 시트(선택)   : REF_ID 에 ID 를 넣으면 같은 방식으로 감시한다. 빈 문자열이면 건너뜀
 *
 * ② 실집행 시트 2종 → sync-recommended : 누적 20건 이상 채널을 추천 목록에 자동 추가(추가 전용)
 *   - 카페 발행이력   : 1_mxwQuogahODPT0J24wFSS0iEytJuEkAQwSF9tml2V8 · `발행이력` 탭 D열(카페명)
 *     → cafe.html `⭐ 자주 쓰는 카페` 탭
 *   - 핫딜 실행       : 1NDx6HP1--5dGO6VqYIpbHZBzDCmOJxinOYFXdoHSpFM · `핫딜 일자별 정리` 탭 L열(채널명)
 *     → index.html 추천 뱃지(카페 핫딜 / 커뮤니티 핫딜 / 커뮤니티 일반배포)
 *   집계는 이 스크립트가 직접 하고(시트 읽기 권한은 계정 권한), 결과만 GitHub 로 보낸다.
 *   워크플로우가 assets/recommended.json 에 합치며, 한 번 들어간 추천은 빼지 않는다.
 *
 * ③ SPA_계정(업데이트)2 → sync-spa : `[신규]맘카페:일반인계정` 탭의 가능(H열)·진입불가(P열)을 cafe_data.json 에 반영
 *   - SPA_계정(업데이트)2 : 1-t8-QOqdUZeSJ0imCIR_JfJgJmZYAhixKfjneszm0zs · 탭 `[신규]맘카페:일반인계정` (gid 1713127468)
 *   - 편집 → onSpreadsheetEdit(e) → 90초 뒤 pushSpaAccounts() → 요약 payload(gzip+base64 · {슬러그, 가능, 진입불가})
 *     → workflow_dispatch(sync-spa.yml) → tools/sync_spa_accounts.py 가 cafe_data.json 갱신·커밋·배포
 *   - 규칙(대표 확정): 가능(H) >= 3 이고 진입불가(P) 아님 → 발행 가능(c[9]='O', c[15]=0)
 *                     가능(H) <= 2 이거나 진입불가(P)     → 별도 문의(c[9]='X', 진입불가면 c[15]=1)
 *
 * 동작
 *   편집 → onSpreadsheetEdit(e) → 90초 뒤 예약(연속 편집은 마지막 기준 재예약)
 *   → triggerSyncSheets() / pushRecommended() → workflow_dispatch / repository_dispatch
 *   → 워크플로우가 파일을 갱신·커밋·배포
 *   매일 1회 pushRecommended() 도 돈다(편집 흔적이 없어도 하루 한 번은 맞춘다).
 *
 * 설치: setupTriggers() + setupRecommendedTriggers() 1회 실행
 * 비밀값: 프로젝트 설정 > 스크립트 속성 > GH_TOKEN (fine-grained PAT · Actions: Read and write)
 */

var CAFE_ID       = '1xXx0xDj4ri0iQXWkO5F6FxmNpOzcugdpw23aRFnbLpE';
var PRESS_ID      = '1A3J-Kbp4Z2j4ImcpKTsHrp0Gs3JmL8BNmAENPCuzZpA';
var REF_ID        = '';   // 레퍼런스 시트 ID (미설정이면 감시 대상에서 제외)
var GH_OWNER      = 'rlwls02145-cell';
var GH_REPO       = 'Strongpeople-list';
var GH_WORKFLOW   = 'sync-sheets.yml';
var GH_REF        = 'main';
var DEBOUNCE_MS   = 90 * 1000;
var PENDING_KEY   = 'PENDING_SYNC_TRIGGER_ID';
var LAST_EDIT_KEY = 'LAST_EDIT_AT';
var LAST_DISPATCH_KEY = 'LAST_DISPATCH_AT';

/* ── 실집행 빈도 → 추천 자동 집계 ── */
var REC_CAFE_ID   = '1_mxwQuogahODPT0J24wFSS0iEytJuEkAQwSF9tml2V8';   // 카페 발행이력
var REC_CAFE_TAB  = '발행이력';
var REC_CAFE_COL  = 4;     // D열 = 카페명
var REC_HOT_ID    = '1NDx6HP1--5dGO6VqYIpbHZBzDCmOJxinOYFXdoHSpFM';   // 핫딜 실행
var REC_HOT_TAB   = '핫딜 일자별 정리';
var REC_HOT_COL   = 12;    // L열 = 채널명
var REC_THRESHOLD = 20;    // 누적 20건 이상 (대표 확정)
var REC_WORKFLOW  = 'sync-recommended.yml';
var REC_PENDING_KEY = 'PENDING_RECOMMENDED_TRIGGER_ID';
var REC_LAST_KEY  = 'LAST_RECOMMENDED_DISPATCH';

/* ── SPA_계정(업데이트)2 → cafe_data.json 발행 가능/진입불가 실시간 반영 ── */
var SPA_ID          = '1-t8-QOqdUZeSJ0imCIR_JfJgJmZYAhixKfjneszm0zs';   // SPA_계정(업데이트)2 (편집 권한 있음)
var SPA_TAB         = '[신규]맘카페:일반인계정';                          // gid 1713127468
var SPA_WORKFLOW    = 'sync-spa.yml';
var SPA_FIRST_ROW   = 10;   // 9행이 머리글, 10행부터 데이터
var SPA_COL_H       = 8;    // H열 = 가능(건수)
var SPA_COL_J       = 10;   // J열 = 카페명
var SPA_COL_K       = 11;   // K열 = 카페 URL
var SPA_COL_P       = 16;   // P열 = 진입불가(✔)
var SPA_PENDING_KEY = 'PENDING_SPA_TRIGGER_ID';
var SPA_LAST_KEY    = 'LAST_SPA_DISPATCH';

/** 시트 편집 시 실행되는 installable onEdit 핸들러 (네 시트 공통) */
function onSpreadsheetEdit(e) {
  try {
    var ss = (e && e.source) ? e.source : null;
    if (!ss && e && e.range) ss = e.range.getSheet().getParent();
    if (!ss) return;
    var id = ss.getId();
    var stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss');

    if (id === REC_CAFE_ID || id === REC_HOT_ID) {
      PropertiesService.getScriptProperties().setProperty('LAST_REC_EDIT_AT', stamp + ' / ' + ss.getName());
      scheduleRecommended_(stamp + ' / ' + ss.getName());
      return;
    }
    if (id === SPA_ID) {
      // H(가능)·P(진입불가) 등 이 탭의 편집 → 90초 디바운스 뒤 cafe_data.json 반영
      PropertiesService.getScriptProperties().setProperty('LAST_SPA_EDIT_AT', stamp + ' / ' + ss.getName());
      scheduleSpa_(stamp + ' / ' + ss.getName());
      return;
    }
    if (id !== CAFE_ID && id !== PRESS_ID && !(REF_ID && id === REF_ID)) return;

    PropertiesService.getScriptProperties().setProperty(LAST_EDIT_KEY, stamp + ' / ' + ss.getName());
    scheduleSync_(stamp + ' / ' + ss.getName());
  } catch (err) {
    console.error('onSpreadsheetEdit 오류: ' + err);
  }
}

/** 동시에 들어온 편집이 트리거를 겹쳐 만들지 않도록 '삭제 → 생성 → ID 저장'을 한 번에 하나만 실행한다.
 *  잠금이 없으면 ID 를 덮어써 지워지지 않는 1회용 트리거가 쌓인다(프로젝트 한도 20개). */
function withLock_(fn) {
  var lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    return fn();
  } finally {
    lock.releaseLock();
  }
}

/** 90초 뒤 triggerSyncSheets 실행 예약 (기존 대기 트리거는 삭제 후 재예약) */
function scheduleSync_(reason) {
  withLock_(function () {
    var props = PropertiesService.getScriptProperties();
    deletePending_(PENDING_KEY);

    var trig = ScriptApp.newTrigger('triggerSyncSheets')
      .timeBased()
      .after(DEBOUNCE_MS)
      .create();
    props.setProperty(PENDING_KEY, trig.getUniqueId());
    props.setProperty('PENDING_REASON', String(reason || ''));
    console.log('동기화 예약: ' + reason + ' / ' + trig.getUniqueId());
  });
}

/** 90초 뒤 pushRecommended 실행 예약 (연속 편집은 마지막 기준) */
function scheduleRecommended_(reason) {
  withLock_(function () {
    var props = PropertiesService.getScriptProperties();
    deletePending_(REC_PENDING_KEY);

    var trig = ScriptApp.newTrigger('pushRecommended')
      .timeBased()
      .after(DEBOUNCE_MS)
      .create();
    props.setProperty(REC_PENDING_KEY, trig.getUniqueId());
    props.setProperty('PENDING_REC_REASON', String(reason || ''));
    console.log('추천 집계 예약: ' + reason + ' / ' + trig.getUniqueId());
  });
}

/** 90초 뒤 pushSpaAccounts 실행 예약 (연속 편집은 마지막 기준) */
function scheduleSpa_(reason) {
  withLock_(function () {
    var props = PropertiesService.getScriptProperties();
    deletePending_(SPA_PENDING_KEY);

    var trig = ScriptApp.newTrigger('pushSpaAccounts')
      .timeBased()
      .after(DEBOUNCE_MS)
      .create();
    props.setProperty(SPA_PENDING_KEY, trig.getUniqueId());
    props.setProperty('PENDING_SPA_REASON', String(reason || ''));
    console.log('SPA 동기화 예약: ' + reason + ' / ' + trig.getUniqueId());
  });
}

/** 예약된 대기 트리거가 있으면 삭제 (중복 실행 방지) */
function deletePending_(key) {
  var props = PropertiesService.getScriptProperties();
  var pending = props.getProperty(key || PENDING_KEY);
  if (!pending) return;
  try {
    var triggers = ScriptApp.getProjectTriggers();
    for (var i = 0; i < triggers.length; i++) {
      if (triggers[i].getUniqueId() === pending) ScriptApp.deleteTrigger(triggers[i]);
    }
  } catch (err) {
    console.error('대기 트리거 삭제 실패: ' + err);
  }
  props.deleteProperty(key || PENDING_KEY);
}

/** GitHub Actions sync-sheets 워크플로우를 workflow_dispatch 로 실행 */
function triggerSyncSheets() {
  var props = PropertiesService.getScriptProperties();
  withLock_(function () { deletePending_(PENDING_KEY); });

  var token = props.getProperty('GH_TOKEN') || props.getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('스크립트 속성에 GH_TOKEN 이 없습니다.');

  var url = 'https://api.github.com/repos/' + GH_OWNER + '/' + GH_REPO +
            '/actions/workflows/' + GH_WORKFLOW + '/dispatches';
  var res = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    headers: {
      Authorization: 'Bearer ' + token,
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28'
    },
    payload: JSON.stringify({ ref: GH_REF }),
    muteHttpExceptions: true
  });

  var code = res.getResponseCode();
  var stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss');
  props.setProperty(LAST_DISPATCH_KEY, stamp + ' / ' + code);

  if (code !== 204 && code !== 200) {
    throw new Error('GitHub dispatch 실패 (' + code + '): ' + res.getContentText());
  }
  console.log('GitHub dispatch 성공 (' + code + ') ' + stamp);
}

/* ── 실집행 빈도 집계 ───────────────────────────────────────── */

/** 한 시트의 한 열을 읽어 {이름: 건수} 로 센다 (빈 칸·헤더 제외) */
function countColumn_(sheetId, tabName, col) {
  var ss = SpreadsheetApp.openById(sheetId);
  var sh = ss.getSheetByName(tabName);
  if (!sh) throw new Error('탭을 찾지 못했습니다: ' + tabName + ' (' + sheetId + ')');
  var last = sh.getLastRow();
  if (last < 2) return {};
  var vals = sh.getRange(2, col, last - 1, 1).getValues();
  var out = {};
  for (var i = 0; i < vals.length; i++) {
    var v = vals[i][0];
    if (v === null || v === '') continue;
    var s = String(v).replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, '');
    if (!s) continue;
    out[s] = (out[s] || 0) + 1;
  }
  return out;
}

/** 건수 많은 순으로 [이름...] */
function aboveThreshold_(counts, threshold) {
  var keys = Object.keys(counts);
  keys.sort(function (a, b) { return counts[b] - counts[a] || (a < b ? -1 : a > b ? 1 : 0); });
  var out = [];
  for (var i = 0; i < keys.length; i++) {
    if (counts[keys[i]] >= threshold) out.push(keys[i]);
  }
  return out;
}

/** 두 시트 누적 20건 이상 채널 집계 결과 (테스트용으로도 그대로 실행 가능) */
function collectRecommended() {
  var cafeCounts = countColumn_(REC_CAFE_ID, REC_CAFE_TAB, REC_CAFE_COL);
  var hotCounts = countColumn_(REC_HOT_ID, REC_HOT_TAB, REC_HOT_COL);
  var out = {
    source: 'appsscript',
    threshold: REC_THRESHOLD,
    generated_at: Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm'),
    cafe_total: Object.keys(cafeCounts).length,
    hot_total: Object.keys(hotCounts).length,
    cafe: aboveThreshold_(cafeCounts, REC_THRESHOLD),
    hotdeal: aboveThreshold_(hotCounts, REC_THRESHOLD)
  };
  console.log('카페 ' + out.cafe.length + '/' + out.cafe_total + '곳 · 핫딜 ' +
              out.hotdeal.length + '/' + out.hot_total + '곳 (누적 ' + REC_THRESHOLD + '건 이상)');
  return out;
}

/** 집계 → workflow_dispatch(sync-recommended) 로 GitHub 에 넘긴다
 *  GH_TOKEN 은 Actions 전용이라 repository_dispatch(Contents 권한 필요) 는 403 이 난다.
 *  workflow_dispatch 는 Actions:write 면 되고, 집계 결과는 inputs.payload 로 넘긴다. */
function pushRecommended() {
  var props = PropertiesService.getScriptProperties();
  withLock_(function () { deletePending_(REC_PENDING_KEY); });

  var token = props.getProperty('GH_TOKEN') || props.getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('스크립트 속성에 GH_TOKEN 이 없습니다.');

  var payload = collectRecommended();
  var cafe = payload.cafe, hotdeal = payload.hotdeal;
  var payloadText = JSON.stringify(payload);
  if (payloadText.length > 60000) throw new Error('payload 이 너무 큽니다: ' + payloadText.length + ' bytes');

  var url = 'https://api.github.com/repos/' + GH_OWNER + '/' + GH_REPO +
            '/actions/workflows/' + REC_WORKFLOW + '/dispatches';
  var res = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    headers: {
      Authorization: 'Bearer ' + token,
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28'
    },
    payload: JSON.stringify({ ref: GH_REF, inputs: { payload: payloadText } }),
    muteHttpExceptions: true
  });

  var code = res.getResponseCode();
  var stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss');
  props.setProperty(REC_LAST_KEY, stamp + ' / ' + code + ' / 카페 ' + cafe.length + ' · 핫딜 ' + hotdeal.length);
  if (code !== 204 && code !== 200) {
    throw new Error('추천 dispatch 실패 (' + code + '): ' + res.getContentText());
  }
  console.log('추천 dispatch 성공 (' + code + ') ' + stamp + ' · 카페 ' + cafe.length + '곳 · 핫딜 ' + hotdeal.length + '곳');
}

/* ── SPA_계정(업데이트)2 → cafe_data.json 발행 가능/진입불가 ───────────── */

/** 카페 URL → 슬러그 (https://cafe.naver.com/xxx?tc=.. → xxx). tools/sync_spa_accounts.py 와 같은 규칙 */
function spaSlug_(url) {
  var u = String(url || '').replace(/\s+/g, '').toLowerCase();
  var m = u.match(/cafe\.naver\.com\/([^\/?#]+)/);
  return m ? m[1] : u;
}

/** SPA_계정(업데이트)2 `[신규]맘카페:일반인계정` → {v, at, rows:[[슬러그, 가능(H), 진입불가(P) 0/1(중복 슬러그만 이름 4번째)]]}
 *  이름은 슬러그가 겹치는 행에만 붙인다(payload 절약). 가능(H)은 숫자, 진입불가(P)는 체크 여부 0/1. */
function collectSpaAccounts() {
  var ss = SpreadsheetApp.openById(SPA_ID);
  var sh = ss.getSheetByName(SPA_TAB);
  if (!sh) throw new Error('탭을 찾지 못했습니다: ' + SPA_TAB + ' (' + SPA_ID + ')');
  var last = sh.getLastRow();
  if (last < SPA_FIRST_ROW) throw new Error('SPA_계정2 탭에 데이터가 없습니다: ' + SPA_TAB);

  var n = last - SPA_FIRST_ROW + 1;
  var width = Math.max(SPA_COL_J, SPA_COL_K, SPA_COL_P, SPA_COL_H);
  var vals = sh.getRange(SPA_FIRST_ROW, 1, n, width).getValues();

  var rows = [], names = [], counts = {};
  for (var i = 0; i < vals.length; i++) {
    var r = vals[i];
    var name = String(r[SPA_COL_J - 1] === null ? '' : r[SPA_COL_J - 1]).trim();
    var url = String(r[SPA_COL_K - 1] === null ? '' : r[SPA_COL_K - 1]).trim();
    if (!name || !url) continue;
    var s = spaSlug_(url);
    var h = Number(String(r[SPA_COL_H - 1] === null ? '' : r[SPA_COL_H - 1]).replace(/,/g, '')) || 0;
    var p = String(r[SPA_COL_P - 1] === null ? '' : r[SPA_COL_P - 1]).trim() ? 1 : 0;
    counts[s] = (counts[s] || 0) + 1;
    names.push(name);
    rows.push([s, h, p]);
  }
  for (var j = 0; j < rows.length; j++) {
    if (counts[rows[j][0]] > 1) rows[j].push(names[j]);   // 슬러그가 겹치는 행만 이름을 붙임
  }
  return {
    v: 1,
    at: Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss'),
    rows: rows
  };
}

/** SPA_계정(업데이트)2 요약 → gzip+base64 payload → workflow_dispatch(sync-spa.yml)
 *  전체 행(3,084행)을 보내도 gzip+base64 로 3만 자 안팎이라 workflow_dispatch inputs(65,535자)에 들어간다. */
function pushSpaAccounts() {
  var props = PropertiesService.getScriptProperties();
  withLock_(function () { deletePending_(SPA_PENDING_KEY); });

  var token = props.getProperty('GH_TOKEN') || props.getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('스크립트 속성에 GH_TOKEN 이 없습니다.');

  var body = collectSpaAccounts();
  var json = JSON.stringify(body);
  var gz = Utilities.gzip(Utilities.newBlob(json, 'application/json', 'spa_rows.json'));
  var payloadText = JSON.stringify({ v: 1, at: body.at, gz: 1, b64: Utilities.base64Encode(gz.getBytes()) });
  if (payloadText.length > 60000) throw new Error('payload 이 너무 큽니다: ' + payloadText.length + ' bytes');

  var url = 'https://api.github.com/repos/' + GH_OWNER + '/' + GH_REPO +
            '/actions/workflows/' + SPA_WORKFLOW + '/dispatches';
  var res = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    headers: {
      Authorization: 'Bearer ' + token,
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28'
    },
    payload: JSON.stringify({ ref: GH_REF, inputs: { payload: payloadText } }),
    muteHttpExceptions: true
  });

  var code = res.getResponseCode();
  var stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss');
  props.setProperty(SPA_LAST_KEY, stamp + ' / ' + code + ' / ' + body.rows.length + '행');
  if (code !== 204 && code !== 200) {
    throw new Error('SPA dispatch 실패 (' + code + '): ' + res.getContentText());
  }
  console.log('SPA dispatch 성공 (' + code + ') ' + stamp + ' · ' + body.rows.length + '행 · payload ' + payloadText.length + ' chars');
}

/** 매일 1회 SPA_계정2 반영 트리거(12:30 · 매일 12:00 sync-sheets 뒤) 등록 — 편집이 없어도 하루 한 번은 SPA 값으로 맞춘다 */
function setupSpaTriggers() {
  var existing = ScriptApp.getProjectTriggers();
  for (var i = 0; i < existing.length; i++) {
    if (existing[i].getHandlerFunction() === 'pushSpaAccounts' &&
        existing[i].getEventType() === ScriptApp.EventType.CLOCK) {
      ScriptApp.deleteTrigger(existing[i]);
    }
  }
  var t = ScriptApp.newTrigger('pushSpaAccounts')
    .timeBased()
    .everyDays(1)
    .atHour(12)
    .nearMinute(30)
    .create();
  console.log('매일 SPA 반영 트리거: ' + t.getUniqueId() + ' | ' + t.getEventType());
  return t.getUniqueId();
}

/** 에디터에서 실행하는 자체 시험: SPA_계정2 편집이 온 것처럼 onSpreadsheetEdit 를 불러
 *  90초 뒤 pushSpaAccounts 가 도는지 끝까지 확인한다(시트는 바꾸지 않음). */
function testSpaSync() {
  onSpreadsheetEdit({ source: SpreadsheetApp.openById(SPA_ID) });
  console.log('testSpaSync 예약 완료 — 90초 뒤 pushSpaAccounts 실행 예정');
  return status_();
}

/** 최초 1회 실행: 네 시트에 installable onEdit 트리거를 중복 없이 등록 */
function setupTriggers() {
  var ids = [CAFE_ID, PRESS_ID, REC_CAFE_ID, REC_HOT_ID, SPA_ID];
  if (REF_ID) ids.push(REF_ID);

  var existing = ScriptApp.getProjectTriggers();
  for (var i = 0; i < existing.length; i++) {
    if (existing[i].getHandlerFunction() === 'onSpreadsheetEdit') {
      ScriptApp.deleteTrigger(existing[i]);
    }
  }
  deletePending_(PENDING_KEY);
  deletePending_(REC_PENDING_KEY);
  deletePending_(SPA_PENDING_KEY);

  var created = [];
  for (var j = 0; j < ids.length; j++) {
    var t = ScriptApp.newTrigger('onSpreadsheetEdit')
      .forSpreadsheet(ids[j])
      .onEdit()
      .create();
    created.push(ids[j] + ' / ' + t.getUniqueId());
  }

  console.log('등록된 트리거: ' + listTriggers().join(' || '));
  return created;
}

/** 최초 1회 실행: 매일 1회 추천 집계 트리거 등록(중복 없이) */
function setupRecommendedTriggers() {
  var existing = ScriptApp.getProjectTriggers();
  for (var i = 0; i < existing.length; i++) {
    if (existing[i].getHandlerFunction() === 'pushRecommended') {
      ScriptApp.deleteTrigger(existing[i]);
    }
  }
  var t = ScriptApp.newTrigger('pushRecommended')
    .timeBased()
    .everyDays(1)
    .atHour(12)
    .nearMinute(20)
    .create();
  console.log('매일 추천 집계 트리거: ' + t.getUniqueId() + ' | ' + t.getTriggerSource() +
              ' | 시간대 ' + Session.getScriptTimeZone());
  return t.getUniqueId();
}

/** 쌓인 1회용 트리거 정리: 예약용 시간 트리거를 모두 지우고 매일 12:20 집계 1개만 다시 만든다.
 *  시트 편집 감시(onSpreadsheetEdit)는 건드리지 않는다. */
function cleanupTriggers() {
  return withLock_(function () {
    var triggers = ScriptApp.getProjectTriggers();
    var removed = 0;
    for (var i = 0; i < triggers.length; i++) {
      var fn = triggers[i].getHandlerFunction();
      if (fn === 'triggerSyncSheets' || fn === 'pushRecommended') {
        ScriptApp.deleteTrigger(triggers[i]);
        removed++;
      }
    }
    var props = PropertiesService.getScriptProperties();
    props.deleteProperty(PENDING_KEY);
    props.deleteProperty(REC_PENDING_KEY);
    setupRecommendedTriggers();
    console.log('정리: 삭제 ' + removed + '개 · 현재 ' + listTriggers().length + '개');
    console.log(listTriggers().join('\n'));
    return removed;
  });
}

/** 트리거 목록 확인용 (실행 로그 확인) */
function listTriggers() {
  var out = [];
  var triggers = ScriptApp.getProjectTriggers();
  for (var i = 0; i < triggers.length; i++) {
    var t = triggers[i];
    out.push(t.getHandlerFunction() + ' | ' + t.getEventType() + ' | ' +
             (t.getTriggerSourceId ? t.getTriggerSourceId() : '-') + ' | ' + t.getUniqueId());
  }
  return out;
}

/** 상태 확인용: 마지막 편집·마지막 dispatch 시각과 트리거 목록 */
function status_() {
  var props = PropertiesService.getScriptProperties();
  var out = {
    lastEdit: props.getProperty(LAST_EDIT_KEY),
    lastDispatch: props.getProperty(LAST_DISPATCH_KEY),
    lastRecEdit: props.getProperty('LAST_REC_EDIT_AT'),
    lastRecDispatch: props.getProperty(REC_LAST_KEY),
    lastSpaEdit: props.getProperty('LAST_SPA_EDIT_AT'),
    lastSpaDispatch: props.getProperty(SPA_LAST_KEY),
    pendingSpa: props.getProperty(SPA_PENDING_KEY),
    pending: props.getProperty(PENDING_KEY),
    pendingReason: props.getProperty('PENDING_REASON'),
    pendingRec: props.getProperty(REC_PENDING_KEY),
    hasToken: !!(props.getProperty('GH_TOKEN') || props.getProperty('GITHUB_TOKEN')),
    timezone: Session.getScriptTimeZone(),
    triggers: listTriggers()
  };
  console.log(JSON.stringify(out, null, 2));
  return out;
}

/* ── [초안] 사내 staff-cafe.html → 활동정지·등급하락 즉시 시트 반영 (웹앱 doPost) ───────────────
 * 배포: 배포 > 새 배포 > 유형 '웹 앱' · 실행 사용자 '나' · 액세스 '모든 사용자'(PIN 으로 보호) → 웹앱 URL 을 staff-cafe.html 상단에 입력.
 * 비밀값: 스크립트 속성 STAFF_PIN (사내 PIN). 코드·저장소에 PIN 을 적지 않는다.
 * 요청(text/plain 의 JSON · CORS 사전요청 회피):
 *   { "pin":"****", "dryRun":false, "items":[ { "cafe":"덕양맘모여라", "url":"https://cafe.naver.com/twdestiny",
 *                                                "ids":["qkscks1999"], "status":"활정" | "하락" | "X" } ] }
 * 동작: SPA_TAB 의 J(카페명)/K(URL) 로 행을 찾고(URL 슬러그 우선, 없으면 카페명 정확 일치) → 그 행의 셀에서 계정 ID 와
 *       정확히 같은 값을 가진 칸을 찾아 status 로 바꾼 뒤(활정='활정' · 하락='하락' · 그 외 'X') 90초 뒤 pushSpaAccounts() 를 예약한다.
 * 안전장치: PIN 불일치 거부 · 행/ID 가 0건이거나 2건 이상이면 그 항목은 건드리지 않고 사유만 돌려줌 · dryRun=true 면 쓰기 없이 결과만.
 * ※ 계정 ID 가 시트 어느 열(Q열~)에 있는지는 시트 구조 확인 후 SPA_ID_COL_FROM 으로 고정한다(초안은 Q열부터 끝까지 탐색).
 */
var SPA_ID_COL_FROM = 17;   // Q열부터 계정 ID 칸으로 본다 (초안 · 시트 확인 후 조정)

function doPost(e) {
  var out = function (obj) {
    return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
  };
  try {
    var req = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    var pin = PropertiesService.getScriptProperties().getProperty('STAFF_PIN');
    if (!pin) return out({ ok: false, error: '스크립트 속성 STAFF_PIN 이 없습니다.' });
    if (String(req.pin || '') !== String(pin)) return out({ ok: false, error: 'PIN 이 맞지 않습니다.' });
    var items = req.items || [];
    if (!items.length || items.length > 50) return out({ ok: false, error: 'items 는 1~50건이어야 합니다.' });

    var sh = SpreadsheetApp.openById(SPA_ID).getSheetByName(SPA_TAB);
    if (!sh) return out({ ok: false, error: '탭을 찾지 못했습니다: ' + SPA_TAB });
    var last = sh.getLastRow();
    var width = sh.getLastColumn();
    var vals = sh.getRange(SPA_FIRST_ROW, 1, Math.max(last - SPA_FIRST_ROW + 1, 1), width).getValues();

    var results = [], wrote = 0;
    for (var k = 0; k < items.length; k++) {
      var it = items[k] || {};
      var status = it.status === '활정' || it.status === '활동정지' ? '활정'
                 : (it.status === '하락' || it.status === '등급하락' ? '하락' : 'X');
      var slug = it.url ? spaSlug_(it.url) : '';
      var cname = String(it.cafe || '').replace(/\s+/g, '');
      var rowIdx = [];
      for (var i = 0; i < vals.length; i++) {
        var nm = String(vals[i][SPA_COL_J - 1] || '').replace(/\s+/g, '');
        var ur = String(vals[i][SPA_COL_K - 1] || '');
        if (slug ? spaSlug_(ur) === slug : (cname && nm === cname)) rowIdx.push(i);
      }
      if (slug && rowIdx.length > 1 && cname) {          // 같은 슬러그 여러 행 → 카페명으로 좁힘
        rowIdx = rowIdx.filter(function (i2) {
          return String(vals[i2][SPA_COL_J - 1] || '').replace(/\s+/g, '') === cname;
        });
      }
      if (rowIdx.length !== 1) {
        results.push({ cafe: it.cafe, ok: false, reason: rowIdx.length ? '카페 행이 ' + rowIdx.length + '개로 모호' : '카페 행을 찾지 못함' });
        continue;
      }
      var ri = rowIdx[0];
      var done = [], miss = [];
      var ids = it.ids || [];
      if (it.all && !ids.length) {   // '전부 활동 정지': 이 행의 계정 ID 칸(Q열~) 중 값이 있는 칸 전체
        for (var c0 = SPA_ID_COL_FROM - 1; c0 < width; c0++) {
          var v0 = String(vals[ri][c0] || '').trim();
          if (v0 && v0 !== 'X' && v0 !== '활정' && v0 !== '하락') {
            if (!req.dryRun) { sh.getRange(SPA_FIRST_ROW + ri, c0 + 1).setValue(status); wrote++; }
            done.push(v0);
          }
        }
      }
      for (var q = 0; q < ids.length; q++) {
        var id = String(ids[q] || '').trim().toLowerCase();
        if (!id) continue;
        var hits = [];
        for (var c = SPA_ID_COL_FROM - 1; c < width; c++) {
          if (String(vals[ri][c] || '').trim().toLowerCase() === id) hits.push(c);
        }
        if (hits.length !== 1) { miss.push(id + (hits.length ? '(중복 ' + hits.length + ')' : '(없음)')); continue; }
        if (!req.dryRun) {
          sh.getRange(SPA_FIRST_ROW + ri, hits[0] + 1).setValue(status === 'X' ? 'X' : status);
          wrote++;
        }
        done.push(id);
      }
      results.push({ cafe: it.cafe, row: SPA_FIRST_ROW + ri, status: status, done: done, miss: miss, ok: miss.length === 0 && done.length > 0 });
    }
    if (wrote > 0) scheduleSpa_('staff-cafe doPost ' + wrote + '셀');   // 90초 뒤 pushSpaAccounts
    return out({ ok: true, dryRun: !!req.dryRun, wrote: wrote, results: results });
  } catch (err) {
    return out({ ok: false, error: String(err && err.message || err) });
  }
}

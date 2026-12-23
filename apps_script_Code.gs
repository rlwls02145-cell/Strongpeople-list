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

/* ── 사내 staff-cafe.html 웹앱 (doGet · doPost) — SPA_계정(업데이트)2 `[신규]맘카페:일반인계정` 4열 블록 · O/X/T ─────────────
 * 시트 구조(2026-12-17 실측): 계정 1명 = 4열 블록 [R 계정상태창 · S ID/닉네임 · T 이름/비고 · U 공백], 다음 블록은 V·Z·AD … 끝열까지.
 *   1행 IP(상태창 열) · 2행 활용상태(상태창 열) · 3행 ID(ID열)·이름(다음 열) · 4행 성별(다음 열 · PW는 응답 제외) · 7행 페르소나(ID열)
 *   10행~ 카페 행: 상태창 칸에 O(발행 가능) / X(탈퇴 대기) / T(탈퇴 완료)
 * 상태 규칙(대표 확정): 활정·등급하락 → X(사람이 직접 탈퇴해야 하는 대기, 자동 T 전환 금지) · 탈퇴 → T
 * 배포: 웹 앱 · 실행 사용자 '나' · 액세스 '모든 사용자'. 사내 PIN 은 쓰지 않는다(2026-12-17 대표 지시).
 * 요청: GET ?action=counts|history|presets  /  POST(text/plain JSON) {action, ...}
 *   update(기본): { items:[{cafe,url,ids:[],all:bool,status:'활정'|'하락'|'등급하락'|'X'|'탈퇴'|'T'}], dryRun }
 *   lookup {cafe,url} · x_queue · history · undo {k} · counts · presets · preset_save {preset,orig} · preset_delete {n}
 * 안전장치: 카페 행/ID 가 0건이거나 2건 이상이면 건드리지 않고 사유만 돌려줌 · dryRun 은 쓰기 없음 ·
 *           실제 반영(X/T)은 PropertiesService 에 최근 20건(시각·카페·ID·이전→변경) 이력을 남기고 undo 로 되돌린다.
 */
var SPA_STATUS_COL0 = 17;     // R열(0-based) = 첫 블록의 계정상태창. ID 는 +1(S), 이름·비고는 +2(T), 다음 블록은 +4
var SPA_BLOCK_W     = 4;
var HIST_KEY        = 'STAFF_HISTORY';
var HIST_MAX        = 20;
var PRESET_KEY      = 'CUSTOM_PRESETS';

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
function str_(v) { return String(v === null || v === undefined ? '' : v).trim(); }
function nowStamp_() { return Utilities.formatDate(new Date(), 'Asia/Seoul', 'MM-dd HH:mm:ss'); }

/** 'O' / 'X' / 'T' 로 정규화. 활정·등급하락·하락·활동정지 → X, 탈퇴·강퇴 → T */
function normStatus_(s) {
  s = str_(s);
  if (s === 'X' || s === 'x' || /활정|활동\s*정지|하락/.test(s)) return 'X';
  if (s === 'T' || s === 't' || /탈퇴|강퇴/.test(s)) return 'T';
  return '';
}

function spaSheet_() {
  var sh = SpreadsheetApp.openById(SPA_ID).getSheetByName(SPA_TAB);
  if (!sh) throw new Error('탭을 찾지 못했습니다: ' + SPA_TAB);
  return sh;
}

/** 1~7행 머리(상단 계정 메타)와 3행의 ID가 있는 4열 블록 목록 */
function spaHead_(sh) {
  var lastCol = sh.getLastColumn(), lastRow = sh.getLastRow();
  var head = sh.getRange(1, 1, 7, lastCol).getValues();
  var blocks = [];
  for (var sc = SPA_STATUS_COL0; sc + 1 < lastCol; sc += SPA_BLOCK_W) {
    var id = str_(head[2][sc + 1]);
    if (id) blocks.push({ sc: sc, ic: sc + 1, id: id });
  }
  return { sh: sh, head: head, blocks: blocks, lastCol: lastCol, lastRow: lastRow };
}

/** 카페 행 찾기: URL 슬러그 우선, 없거나 여러 행이면 카페명으로 좁힘. 반환: 0-based 데이터 인덱스 배열 */
function spaFindRows_(ctx, it, jk) {
  var slug = it.url ? spaSlug_(it.url) : '';
  var cname = str_(it.cafe).replace(/\s+/g, '');
  var idx = [];
  for (var i = 0; i < jk.length; i++) {
    var nm = str_(jk[i][0]).replace(/\s+/g, '');
    if (slug ? spaSlug_(jk[i][1]) === slug : (cname && nm === cname)) idx.push(i);
  }
  if (slug && idx.length > 1 && cname) {
    idx = idx.filter(function (i2) { return str_(jk[i2][0]).replace(/\s+/g, '') === cname; });
  }
  return idx;
}

function spaJK_(ctx) {
  var n = Math.max(ctx.lastRow - SPA_FIRST_ROW + 1, 1);
  return ctx.sh.getRange(SPA_FIRST_ROW, SPA_COL_J, n, 2).getValues();
}

function readHistory_() {
  try { return JSON.parse(PropertiesService.getScriptProperties().getProperty(HIST_KEY) || '[]'); } catch (e) { return []; }
}
function pushHistory_(entries) {
  if (!entries.length) return;
  var h = entries.concat(readHistory_()).slice(0, HIST_MAX);
  PropertiesService.getScriptProperties().setProperty(HIST_KEY, JSON.stringify(h));
}

function readPresets_() {
  try { return JSON.parse(PropertiesService.getScriptProperties().getProperty(PRESET_KEY) || '[]'); } catch (e) { return []; }
}
function cleanList_(a, maxN, maxLen) {
  var out = [];
  (Array.isArray(a) ? a : []).forEach(function (v) {
    v = str_(v).slice(0, maxLen || 40);
    if (v && out.indexOf(v) < 0 && out.length < maxN) out.push(v);
  });
  return out;
}

/* ── 조회 캐시(CacheService, TTL 300초) ──
   값 1개는 100KB 제한이라 결과 JSON을 20,000자 조각(한글 3바이트 기준 약 60KB)으로 나눠 저장한다. 본 키에는 조각 수만 둔다.
   캐시에는 응답 JSON(PW 없음)만 담는다. force:true 면 건너뛰고 새로 읽어 갱신, update·undo 성공 시 counts·x_queue·해당 행 lookup 을 즉시 삭제한다. */
var CACHE_TTL = 300, CACHE_CHUNK = 20000, CK_COUNTS = 'v1:counts', CK_XQ = 'v1:xq';
function cacheGet_(key) {
  try {
    var c = CacheService.getScriptCache(), meta = c.get(key);
    if (!meta) return null;
    var n = Number(meta), keys = [];
    for (var i = 0; i < n; i++) keys.push(key + '~' + i);
    var parts = c.getAll(keys), txt = '';
    for (var j = 0; j < n; j++) { var p = parts[key + '~' + j]; if (p == null) return null; txt += p; }
    return JSON.parse(txt);
  } catch (e) { return null; }
}
function cachePut_(key, obj) {
  try {
    var c = CacheService.getScriptCache(), txt = JSON.stringify(obj), n = Math.ceil(txt.length / CACHE_CHUNK) || 1, put = {};
    if (n > 40) return;
    for (var i = 0; i < n; i++) put[key + '~' + i] = txt.substr(i * CACHE_CHUNK, CACHE_CHUNK);
    put[key] = String(n);
    c.putAll(put, CACHE_TTL);
  } catch (e) { /* 캐시 실패는 조회를 막지 않는다 */ }
}
function cacheDel_(keys) {
  try {
    var c = CacheService.getScriptCache(), metas = c.getAll(keys), all = [];
    keys.forEach(function (k) {
      all.push(k);
      for (var i = 0, n = Number(metas[k]) || 0; i < n; i++) all.push(k + '~' + i);
    });
    c.removeAll(all);
  } catch (e) {}
}
/** 캐시 적중이면 그대로, 아니면(또는 force) fn() 실행 후 ok:true 만 저장 */
function cached_(key, force, fn) {
  if (!force) { var hit = cacheGet_(key); if (hit) { hit.cached = true; return hit; } }
  var res = fn();
  if (res && res.ok) cachePut_(key, res);
  return res;
}
function lkKeys_(cafeName, url) {
  var out = [], slug = url ? spaSlug_(url) : '', nm = str_(cafeName).replace(/\s+/g, '');
  if (slug) out.push('v1:lk:u:' + slug);
  if (nm) out.push('v1:lk:n:' + nm);
  return out;
}
function lkKeyOfReq_(req) {
  var slug = req.url ? spaSlug_(req.url) : '';
  return slug ? 'v1:lk:u:' + slug : 'v1:lk:n:' + str_(req.cafe).replace(/\s+/g, '');
}
/** 쓰기 후: counts·x_queue·바뀐 행(카페명·URL 양쪽 키)의 lookup 캐시 삭제 */
function invalidateRows_(pairs) {
  var keys = [CK_COUNTS, CK_XQ];
  pairs.forEach(function (p) { lkKeys_(p[0], p[1]).forEach(function (k) { if (keys.indexOf(k) < 0) keys.push(k); }); });
  cacheDel_(keys);
}

/* ── 조회 계열 ── */

/** 카페별 실시간 가능 계정 수(H열). 사내 전용 — 공개 cafe_data.json 에는 숫자를 저장하지 않는다. {슬러그: 최댓값} */
function actCounts_(force) { return cached_(CK_COUNTS, force, actCountsRaw_); }
function actCountsRaw_() {
  var sh = spaSheet_(), last = sh.getLastRow();
  var n = Math.max(last - SPA_FIRST_ROW + 1, 1);
  var v = sh.getRange(SPA_FIRST_ROW, SPA_COL_H, n, SPA_COL_K - SPA_COL_H + 1).getValues();
  var out = {}, rows = 0;
  for (var i = 0; i < v.length; i++) {
    var url = str_(v[i][SPA_COL_K - SPA_COL_H]);
    if (!url) continue;
    var s = spaSlug_(url), h = Number(String(v[i][0]).replace(/,/g, '')) || 0;
    if (!(s in out) || h > out[s]) out[s] = h;
    rows++;
  }
  return { ok: true, at: nowStamp_(), rows: rows, counts: out };
}

function stripPhone_(s) {
  return str_(s).replace(/0\d{1,2}[-\s.]?\d{3,4}[-\s.]?\d{4}/g, '').replace(/\s*\n\s*/g, ' · ').replace(/\s{2,}/g, ' ').replace(/^[\s·]+|[\s·]+$/g, '');
}

function blockMeta_(ctx, b) {
  var H = ctx.head;
  return {
    id: b.id, ip: str_(H[0][b.sc]), usage: str_(H[1][b.sc]),
    name: str_(H[2][b.ic + 1]), gender: str_(H[3][b.ic + 1]),   // PW(4행 ID열)는 응답에 싣지 않는다(대표 지시 2026-12-17)
    persona: stripPhone_(H[6][b.ic])
  };
}

function actLookup_(req) {
  if (!str_(req.url) && !str_(req.cafe)) return { ok: false, error: '카페명 또는 URL 이 필요합니다.' };
  return cached_(lkKeyOfReq_(req), req.force === true, function () { return actLookupRaw_(req); });
}
function actLookupRaw_(req) {
  var ctx = spaHead_(spaSheet_()), jk = spaJK_(ctx);
  var idx = spaFindRows_(ctx, req, jk);
  if (!idx.length) return { ok: false, error: '시트에서 카페 행을 찾지 못했습니다.' };
  var matches = [];
  idx.forEach(function (ri) {
    var row = SPA_FIRST_ROW + ri;
    var vals = ctx.sh.getRange(row, 1, 1, ctx.lastCol).getValues()[0];
    var m = { row: row, cafe: str_(jk[ri][0]), url: str_(jk[ri][1]), h: Number(vals[SPA_COL_H - 1]) || 0, ok: [], x: [], t: [] };
    ctx.blocks.forEach(function (b) {
      var st = str_(vals[b.sc]).toUpperCase();
      if (st !== 'O' && st !== 'X' && st !== 'T') return;
      var a = blockMeta_(ctx, b);
      a.nick = str_(vals[b.ic]); a.note = str_(vals[b.ic + 1]); a.status = st;
      (st === 'O' ? m.ok : (st === 'X' ? m.x : m.t)).push(a);
    });
    m.ok.sort(function (p, q) { return (q.usage === '활용 중') - (p.usage === '활용 중'); });   // 활용 중 우선
    matches.push(m);
  });
  return { ok: true, matches: matches };
}

/** 시트 전체에서 상태창이 X(탈퇴 대기)인 칸만 모아 카페별로 */
function actXQueue_(force) { return cached_(CK_XQ, force, actXQueueRaw_); }
function actXQueueRaw_() {
  var ctx = spaHead_(spaSheet_());
  var n = ctx.lastRow - SPA_FIRST_ROW + 1;
  if (n < 1) return { ok: true, cafes: [], total: 0 };
  var jk = spaJK_(ctx);
  var area = ctx.sh.getRange(SPA_FIRST_ROW, SPA_STATUS_COL0 + 1, n, ctx.lastCol - SPA_STATUS_COL0);
  var cells = area.createTextFinder('X').matchCase(true).matchEntireCell(true).findAll();
  var byRow = {}, total = 0;
  cells.forEach(function (c) {
    var col0 = c.getColumn() - 1, off = col0 - SPA_STATUS_COL0;
    if (off % SPA_BLOCK_W !== 0) return;
    var id = str_(ctx.head[2][col0 + 1]);
    if (!id) return;
    var row = c.getRow();
    (byRow[row] = byRow[row] || []).push({ id: id, name: str_(ctx.head[2][col0 + 2]), ip: str_(ctx.head[0][col0]), usage: str_(ctx.head[1][col0]) });
    total++;
  });
  var cafes = Object.keys(byRow).map(Number).sort(function (a, b) { return a - b; }).map(function (row) {
    var r = jk[row - SPA_FIRST_ROW] || ['', ''];
    return { row: row, cafe: str_(r[0]), url: str_(r[1]), accounts: byRow[row] };
  });
  return { ok: true, cafes: cafes, total: total };
}

/* ── 쓰기 ── */

function actUpdate_(req) {
  var items = req.items || [];
  if (!items.length || items.length > 50) return { ok: false, error: 'items 는 1~50건이어야 합니다.' };
  var dry = !!req.dryRun;
  var ctx = spaHead_(spaSheet_()), jk = spaJK_(ctx);
  var results = [], hist = [], wrote = 0, touched = [];
  var stamp = nowStamp_();
  items.forEach(function (it) {
    it = it || {};
    var to = normStatus_(it.status);
    if (!to) { results.push({ cafe: it.cafe, ok: false, reason: '상태는 활정·등급하락(X) 또는 탈퇴(T) 이어야 합니다.' }); return; }
    var idx = spaFindRows_(ctx, it, jk);
    if (idx.length !== 1) {
      results.push({ cafe: it.cafe, ok: false, reason: idx.length ? '카페 행이 ' + idx.length + '개로 모호' : '카페 행을 찾지 못함' });
      return;
    }
    var row = SPA_FIRST_ROW + idx[0];
    var vals = ctx.sh.getRange(row, 1, 1, ctx.lastCol).getValues()[0];
    var done = [], same = [], miss = [], targets = [];
    var ids = (it.ids || []).map(function (s) { return str_(s).toLowerCase(); }).filter(Boolean);
    if (it.all && !ids.length) {   // '전부': 이 행에서 O 인 칸만 지정 상태로
      ctx.blocks.forEach(function (b) { if (str_(vals[b.sc]).toUpperCase() === 'O') targets.push(b); });
      if (!targets.length) miss.push('O 상태 계정 없음');
    }
    ids.forEach(function (id) {
      var hit = ctx.blocks.filter(function (b) { return b.id.toLowerCase() === id; });
      if (hit.length !== 1) { miss.push(id + (hit.length ? '(중복 ' + hit.length + ')' : '(3행에 없음)')); return; }
      targets.push(hit[0]);
    });
    targets.forEach(function (b) {
      var from = str_(vals[b.sc]);
      if (from.toUpperCase() === to) { same.push(b.id); return; }
      if (!dry) {
        ctx.sh.getRange(row, b.sc + 1).setValue(to);
        hist.push({ k: Date.now() + '' + Math.floor(Math.random() * 900 + 100), t: stamp, cafe: str_(jk[idx[0]][0]), id: b.id, from: from, to: to, row: row, col: b.sc + 1 });
        wrote++;
        touched.push([str_(jk[idx[0]][0]), str_(jk[idx[0]][1])]);
      }
      done.push(b.id);
    });
    results.push({ cafe: it.cafe, row: row, status: to, done: done, same: same, miss: miss, ok: miss.length === 0 && (done.length + same.length) > 0 });
  });
  if (wrote) invalidateRows_(touched);
  return { ok: true, dryRun: dry, wrote: wrote, results: results, hist: hist };
}

function actUndo_(req) {
  var h = readHistory_(), e = null;
  for (var i = 0; i < h.length; i++) if (h[i].k === req.k) { e = h[i]; break; }
  if (!e) return { ok: false, error: '이력에서 해당 건을 찾지 못했습니다(20건 초과로 밀렸을 수 있음).' };
  if (e.undone) return { ok: false, error: '이미 되돌린 건입니다.' };
  var sh = spaSheet_(), cell = sh.getRange(e.row, e.col);
  var cur = str_(cell.getValue());
  if (cur !== e.to) return { ok: false, error: '현재 시트 값이 ' + (cur || '(빈칸)') + ' 이라 되돌리지 않았습니다(그 사이 다른 변경).' };
  cell.setValue(e.from);
  e.undone = true;
  var undo = { k: Date.now() + '' + Math.floor(Math.random() * 900 + 100), t: nowStamp_(), cafe: e.cafe, id: e.id, from: e.to, to: e.from, row: e.row, col: e.col, undo: true, undone: true };
  var list = [undo].concat(h).slice(0, HIST_MAX);
  PropertiesService.getScriptProperties().setProperty(HIST_KEY, JSON.stringify(list));
  var jkRow = sh.getRange(e.row, SPA_COL_J, 1, 2).getValues()[0];
  invalidateRows_([[e.cafe, str_(jkRow[1])], [str_(jkRow[0]), str_(jkRow[1])]]);
  return { ok: true, undone: e.id };
}

function actPresetSave_(req) {
  var p = req.preset || {}, n = str_(p.n).slice(0, 20);
  if (!n) return { ok: false, error: '프리셋 이름을 입력하세요.' };
  var item = { n: n, c1n: cleanList_(p.c1n, 11), subs: cleanList_(p.subs, 30), kw: cleanList_(p.kw, 30), ex: cleanList_(p.ex, 30) };
  if (!item.c1n.length && !item.subs.length && !item.kw.length) return { ok: false, error: '대카테고리·세부 키워드·이름 키워드 중 하나는 있어야 합니다.' };
  var list = readPresets_(), orig = str_(req.orig) || n, at = -1;
  list.forEach(function (x, i) { if (x.n === orig) at = i; });
  var dup = list.some(function (x, i) { return x.n === n && i !== at; });
  if (dup) return { ok: false, error: '같은 이름의 프리셋이 이미 있습니다.' };
  if (at >= 0) list[at] = item; else list.push(item);
  if (list.length > 40) return { ok: false, error: '프리셋은 최대 40개입니다.' };
  var txt = JSON.stringify(list);
  if (txt.length > 8500) return { ok: false, error: '저장 용량을 넘었습니다. 안 쓰는 프리셋을 지우세요.' };
  PropertiesService.getScriptProperties().setProperty(PRESET_KEY, txt);
  return { ok: true, presets: list };
}
function actPresetDelete_(req) {
  var n = str_(req.n), list = readPresets_().filter(function (x) { return x.n !== n; });
  PropertiesService.getScriptProperties().setProperty(PRESET_KEY, JSON.stringify(list));
  return { ok: true, presets: list };
}

/** 스크립트 속성 STAFF_ACCESS_KEY 와 대조한다. 미설정이면 거부(fail-closed). 상수 시간 비교. */
function checkStaffKey_(val) {
  var key = str_(PropertiesService.getScriptProperties().getProperty('STAFF_ACCESS_KEY'));
  if (!key) return false; // 키 미설정 = 전부 거부(fail-closed)
  var v = str_(val), diff = key.length ^ v.length;
  for (var i = 0; i < key.length; i++) diff |= key.charCodeAt(i) ^ (v.charCodeAt(i) || 0);
  return diff === 0;
}
function unauthorized_() {
  return json_({ ok: false, error: '사내 접속 키가 필요합니다.', code: 'unauthorized' });
}

function doGet(e) {
  try {
    var a = str_(e && e.parameter && e.parameter.action) || 'ping';
    if (a !== 'ping' && !checkStaffKey_(e.parameter.key)) return unauthorized_();
    if (a === 'counts') return json_(actCounts_(e.parameter.force === '1'));
    if (a === 'history') return json_({ ok: true, history: readHistory_() });
    if (a === 'presets') return json_({ ok: true, presets: readPresets_() });
    return json_({ ok: true, ping: 'staff-cafe webapp v5 (cache)' });
  } catch (err) {
    return json_({ ok: false, error: String(err && err.message || err) });
  }
}

function doPost(e) {
  try {
    var req = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    if (!checkStaffKey_(req.key)) return unauthorized_();
    var a = str_(req.action) || 'update', res;
    if (a === 'counts') res = actCounts_(req.force === true);
    else if (a === 'history') res = { ok: true, history: readHistory_() };
    else if (a === 'presets') res = { ok: true, presets: readPresets_() };
    else if (a === 'lookup') res = actLookup_(req);
    else if (a === 'x_queue') res = actXQueue_(req.force === true);
    else if (a === 'update' || a === 'undo' || a === 'preset_save' || a === 'preset_delete') {
      res = withLock_(function () {
        if (a === 'update') { var r = actUpdate_(req); if (r.ok && r.hist.length) pushHistory_(r.hist); delete r.hist; return r; }
        if (a === 'undo') return actUndo_(req);
        if (a === 'preset_save') return actPresetSave_(req);
        return actPresetDelete_(req);
      });
      if ((a === 'update' && res.wrote > 0) || (a === 'undo' && res.ok)) scheduleSpa_('staff-cafe ' + a);   // 잠금 밖에서 90초 뒤 pushSpaAccounts 예약
    } else res = { ok: false, error: '알 수 없는 action: ' + a };
    return json_(res);
  } catch (err) {
    return json_({ ok: false, error: String(err && err.message || err) });
  }
}

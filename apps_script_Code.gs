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

/** 최초 1회 실행: 네 시트에 installable onEdit 트리거를 중복 없이 등록 */
function setupTriggers() {
  var ids = [CAFE_ID, PRESS_ID, REC_CAFE_ID, REC_HOT_ID];
  if (REF_ID) ids.push(REF_ID);

  var existing = ScriptApp.getProjectTriggers();
  for (var i = 0; i < existing.length; i++) {
    if (existing[i].getHandlerFunction() === 'onSpreadsheetEdit') {
      ScriptApp.deleteTrigger(existing[i]);
    }
  }
  deletePending_(PENDING_KEY);
  deletePending_(REC_PENDING_KEY);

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

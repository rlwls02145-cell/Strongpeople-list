/**
 * (주)강한사람들 시트 2종(+레퍼런스 시트 선택) → GitHub Actions(sync-sheets) 즉시 실행 스크립트
 *
 * 대상 시트
 *   - 강한사람들_카페리스트 : 1xXx0xDj4ri0iQXWkO5F6FxmNpOzcugdpw23aRFnbLpE
 *   - 강한사람들_언론사     : 1A3J-Kbp4Z2j4ImcpKTsHrp0Gs3JmL8BNmAENPCuzZpA
 *   - 레퍼런스 시트(선택)   : REF_ID 에 ID 를 넣으면 같은 방식으로 감시한다. 빈 문자열이면 건너뜀
 *
 * 동작
 *   편집 → onSpreadsheetEdit(e) → 90초 뒤 예약(연속 편집은 마지막 기준 재예약)
 *   → triggerSyncSheets() → workflow_dispatch(sync-sheets.yml, ref: main)
 *   → 워크플로우가 시트를 읽어 cafe.html / press.html / index.html 갱신·커밋·배포
 *
 * 설치: setupTriggers() 1회 실행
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

/** 시트 편집 시 실행되는 installable onEdit 핸들러 (두 시트 공통) */
function onSpreadsheetEdit(e) {
  try {
    var ss = (e && e.source) ? e.source : null;
    if (!ss && e && e.range) ss = e.range.getSheet().getParent();
    if (!ss) return;
    var id = ss.getId();
    if (id !== CAFE_ID && id !== PRESS_ID && !(REF_ID && id === REF_ID)) return;

    var props = PropertiesService.getScriptProperties();
    var stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss');
    props.setProperty(LAST_EDIT_KEY, stamp + ' / ' + ss.getName());

    scheduleSync_(stamp + ' / ' + ss.getName());
  } catch (err) {
    console.error('onSpreadsheetEdit 오류: ' + err);
  }
}

/** 90초 뒤 triggerSyncSheets 실행 예약 (기존 대기 트리거는 삭제 후 재예약) */
function scheduleSync_(reason) {
  var props = PropertiesService.getScriptProperties();
  deletePending_();

  var trig = ScriptApp.newTrigger('triggerSyncSheets')
    .timeBased()
    .after(DEBOUNCE_MS)
    .create();
  props.setProperty(PENDING_KEY, trig.getUniqueId());
  props.setProperty('PENDING_REASON', String(reason || ''));
  console.log('동기화 예약: ' + reason + ' / ' + trig.getUniqueId());
}

/** 예약된 대기 트리거가 있으면 삭제 (중복 실행 방지) */
function deletePending_() {
  var props = PropertiesService.getScriptProperties();
  var pending = props.getProperty(PENDING_KEY);
  if (!pending) return;
  try {
    var triggers = ScriptApp.getProjectTriggers();
    for (var i = 0; i < triggers.length; i++) {
      if (triggers[i].getUniqueId() === pending) ScriptApp.deleteTrigger(triggers[i]);
    }
  } catch (err) {
    console.error('대기 트리거 삭제 실패: ' + err);
  }
  props.deleteProperty(PENDING_KEY);
}

/** GitHub Actions sync-sheets 워크플로우를 workflow_dispatch 로 실행 */
function triggerSyncSheets() {
  var props = PropertiesService.getScriptProperties();
  deletePending_();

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

/** 최초 1회 실행: 두 시트에 installable onEdit 트리거를 중복 없이 등록 */
function setupTriggers() {
  var ids = [CAFE_ID, PRESS_ID];
  if (REF_ID) ids.push(REF_ID);

  var existing = ScriptApp.getProjectTriggers();
  for (var i = 0; i < existing.length; i++) {
    if (existing[i].getHandlerFunction() === 'onSpreadsheetEdit') {
      ScriptApp.deleteTrigger(existing[i]);
    }
  }
  deletePending_();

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
    pending: props.getProperty(PENDING_KEY),
    pendingReason: props.getProperty('PENDING_REASON'),
    hasToken: !!(props.getProperty('GH_TOKEN') || props.getProperty('GITHUB_TOKEN')),
    triggers: listTriggers()
  };
  console.log(JSON.stringify(out, null, 2));
  return out;
}

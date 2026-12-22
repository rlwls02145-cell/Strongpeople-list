/**
 * 카페 발행이력 피드 → GitHub `data/cafe_feed.json` 주 1회 자동 갱신
 *
 * 이 파일은 독립형 앱스크립트 `강한사람들 단가표 자동 동기화`
 * (1lwE4qG8PZqZWhgr8rqpZMtPXRAHz5iHrcfB32pa5EAQeYb0iJTjMrRsX) 안의 `CafeFeed.gs` 로
 * 그대로 들어간다. `apps_script_Code.gs`(=`Code.gs`)와 같은 프로젝트라 GH_OWNER·GH_REPO·GH_REF
 * 전역값을 함께 쓴다.
 *
 * 원본 (계정 권한으로 직접 읽는다)
 *   - 주간 : 1_mxwQuogahODPT0J24wFSS0iEytJuEkAQwSF9tml2V8 · `발행이력` 탭
 *            A 발행일자 · B 업체명 · D 카페명 · E 제목 · F URL · H 아이템 · I 삭제 여부
 *   - 야간 : 1XKOiH_1OF-AIcE75LbBrLfplbFen7ppcjeBcHv3t5Kc · 담당자 8개 탭
 *            A 발행일자 · C 업체명 · E 카페 · F 제목 · G URL · J 삭제여부
 *
 * 동작
 *   syncCafeFeedToGitHub()
 *     → 최근 30일 유효 URL(삭제 제외·cafe.naver.com 게시글만·URL 중복 제거)을 뽑고
 *     → GitHub 에 있는 기존 feed를 받아 30일 구간만 새 값으로 갈아끼우고
 *     → 30일 구간 밖 기존 항목은 날짜와 관계없이 전부 남긴 뒤 (주간·야간 전체 이력 유지, 대표 확정)
 *     → Contents API 로 data/cafe_feed.json 커밋 (내용이 같으면 커밋하지 않음)
 *   주 1회 시간 트리거(setupCafeFeedTrigger)가 위 함수를 부른다.
 *   트리거 등록은 최초 1회 수동 실행. 이후에는 계속 돈다.
 *
 * 비밀값: 프로젝트 설정 > 스크립트 속성 > GH_TOKEN (기존 값 그대로 사용)
 *   Contents: Read and write 가 있어야 커밋된다. 없으면 실행 로그에 403 이 남는다.
 */

var FEED_PATH = 'data/cafe_feed.json';
var FEED_WINDOW_DAYS = 30;   // 매주 다시 읽어 갈아끼우는 구간
var FEED_KEEP_DAYS = null;   // 파일에 남기는 기간(일). null = 무제한(전체 이력)
var FEED_DAY_ID = '1_mxwQuogahODPT0J24wFSS0iEytJuEkAQwSF9tml2V8';
var FEED_DAY_TAB = '발행이력';
var FEED_NIGHT_ID = '1XKOiH_1OF-AIcE75LbBrLfplbFen7ppcjeBcHv3t5Kc';
var FEED_NIGHT_TABS = ['장지선', '장희선', '홍서원', '김주엽', '김시명', '공예원', '박지현', '심희선'];
var FEED_LAST_KEY = 'LAST_CAFE_FEED_SYNC';

/* ── 값 정리 ─────────────────────────────────────────────── */

function feedClean_(v) {
  if (v === null || v === undefined) return '';
  return String(v).replace(/\u200b/g, '').replace(/\s+/g, ' ').replace(/^ | $/g, '');
}

/** Date/문자열 → 'YYYY-MM-DD' (M/D/YYYY·YYYY.MM.DD·하이픈 모두) */
function feedDate_(v) {
  if (v === null || v === undefined || v === '') return '';
  if (v instanceof Date) return Utilities.formatDate(v, 'Asia/Seoul', 'yyyy-MM-dd');
  var s = String(v).replace(/^'/, '').replace(/\s+$/, '');
  var m = s.match(/(\d{4})[^0-9]{0,2}(\d{1,2})[^0-9]{0,2}(\d{1,2})/);
  if (m) return m[1] + '-' + ('0' + m[2]).slice(-2) + '-' + ('0' + m[3]).slice(-2);
  return '';
}

/** cafe.naver.com 게시글 URL 로 정규화. 게시글이 아니면 '' */
function feedUrl_(v) {
  var s = feedClean_(v);
  if (!s) return '';
  s = s.replace(/^\/\//, 'https://');
  var m = s.match(/^https?:\/\/(?:m\.)?cafe\.naver\.com\/([^\/?#]+)(?:\/(\d+))?/i);
  if (!m || !m[2]) return '';
  return 'https://cafe.naver.com/' + m[1] + '/' + m[2];
}

function feedShift_(days) {
  var d = new Date();
  return Utilities.formatDate(new Date(d.getTime() - days * 86400000), 'Asia/Seoul', 'yyyy-MM-dd');
}

/* ── 시트 읽기 ───────────────────────────────────────────── */

/** 한 탭의 [행][열] 값을 돌려준다 (헤더 제외) */
function feedRows_(sheetId, tabName) {
  var ss = SpreadsheetApp.openById(sheetId);
  var sh = ss.getSheetByName(tabName);
  if (!sh) throw new Error('탭을 찾지 못했습니다: ' + tabName + ' (' + sheetId + ')');
  var last = sh.getLastRow();
  if (last < 2) return [];
  return sh.getRange(2, 1, last - 1, 10).getValues();
}

/** 주간 발행이력 → items */
function feedCollectDay_(from, to, stats) {
  var rows = feedRows_(FEED_DAY_ID, FEED_DAY_TAB);
  var out = [];
  for (var i = 0; i < rows.length; i++) {
    var r = rows[i];
    stats.rows++;
    var date = feedDate_(r[0]);
    if (!date) { stats.nodate++; continue; }
    if (date < from || date > to) { stats.out++; continue; }
    if (feedClean_(r[8])) { stats.del++; continue; }
    var url = feedUrl_(r[5]);
    if (!url) { stats.badurl++; continue; }
    out.push({ date: date, source: 'cafe_day', brand: feedClean_(r[1]), cafe: feedClean_(r[3]),
               title: feedClean_(r[4]), url: url, category_raw: feedClean_(r[7]) });
  }
  return out;
}

/** 야간 담당자 8탭 → items */
function feedCollectNight_(from, to, stats) {
  var out = [];
  for (var t = 0; t < FEED_NIGHT_TABS.length; t++) {
    var rows = feedRows_(FEED_NIGHT_ID, FEED_NIGHT_TABS[t]);
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      stats.rows++;
      var date = feedDate_(r[0]);
      if (!date) { stats.nodate++; continue; }
      if (date < from || date > to) { stats.out++; continue; }
      if (feedClean_(r[9])) { stats.del++; continue; }
      var url = feedUrl_(r[6]);
      if (!url) { stats.badurl++; continue; }
      out.push({ date: date, source: 'cafe_night', brand: feedClean_(r[2]), cafe: feedClean_(r[4]),
                 title: feedClean_(r[5]), url: url, category_raw: '' });
    }
  }
  return out;
}

/** 최근 n일 유효 항목 (주간 우선 · URL 중복 제거) */
function collectCafeFeed(days) {
  var to = feedShift_(0);
  var from = feedShift_(days || FEED_WINDOW_DAYS);
  var stats = { rows: 0, nodate: 0, out: 0, del: 0, badurl: 0, dup: 0 };
  var day = feedCollectDay_(from, to, stats);
  var night = feedCollectNight_(from, to, stats);

  var seen = {};
  var items = [];
  day.sort(function (a, b) { return a.date < b.date ? -1 : a.date > b.date ? 1 : 0; });
  night.sort(function (a, b) { return a.date < b.date ? -1 : a.date > b.date ? 1 : 0; });
  var all = day.concat(night);
  for (var i = 0; i < all.length; i++) {
    if (seen[all[i].url]) { stats.dup++; continue; }
    seen[all[i].url] = 1;
    items.push(all[i]);
  }
  var res = { from: from, to: to, items: items, stats: stats, dayCount: day.length, nightCount: night.length };
  console.log('시트 ' + stats.rows + '행 → 기간내 ' + from + '~' + to + ' · 주간 ' + day.length +
              ' · 야간 ' + night.length + ' · 중복 ' + stats.dup + ' → ' + items.length + '건');
  return res;
}

/* ── GitHub ─────────────────────────────────────────────── */

function feedToken_() {
  var props = PropertiesService.getScriptProperties();
  var token = props.getProperty('GH_TOKEN') || props.getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('스크립트 속성에 GH_TOKEN 이 없습니다.');
  return token;
}

function feedHeaders_(token) {
  return {
    Authorization: 'Bearer ' + token,
    Accept: 'application/vnd.github+json',
    'X-GitHub-Api-Version': '2022-11-28'
  };
}

function feedContentsUrl_() {
  return 'https://api.github.com/repos/' + GH_OWNER + '/' + GH_REPO + '/contents/' + FEED_PATH;
}

/** 저장소에 있는 현재 feed (없으면 빈 뼈대)
 *  Contents API 는 1MB 넘는 파일의 본문을 주지 않는다(content=''/encoding=none).
 *  그래서 sha 는 API 에서, 본문은 raw 에서 받는다. 본문을 못 읽으면 덮어쓰지 않고 멈춘다. */
function feedGetRemote_(token) {
  var meta = UrlFetchApp.fetch(feedContentsUrl_() + '?ref=' + GH_REF, {
    method: 'get', headers: feedHeaders_(token), muteHttpExceptions: true
  });
  var code = meta.getResponseCode();
  if (code === 404) return { sha: '', payload: { items: [] } };
  if (code !== 200) throw new Error('feed 조회 실패 (' + code + '): ' + meta.getContentText());
  var sha = JSON.parse(meta.getContentText()).sha;

  var rawUrl = 'https://raw.githubusercontent.com/' + GH_OWNER + '/' + GH_REPO + '/' + GH_REF + '/' + FEED_PATH;
  var raw = UrlFetchApp.fetch(rawUrl, { method: 'get', headers: feedHeaders_(token), muteHttpExceptions: true });
  if (raw.getResponseCode() !== 200) {
    throw new Error('feed 본문 조회 실패 (' + raw.getResponseCode() + ') — 덮어쓰지 않고 중단');
  }
  var payload;
  try { payload = JSON.parse(raw.getContentText()); } catch (e) {
    throw new Error('feed 본문 JSON 해석 실패 — 덮어쓰지 않고 중단: ' + e);
  }
  if (!payload || !payload.items) throw new Error('feed 본문에 items 가 없습니다 — 덮어쓰지 않고 중단');
  return { sha: sha, payload: payload };
}

/** 30일 구간만 새 값으로 바꾸고 나머지 기존 항목은 전부 남긴 목록 (FEED_KEEP_DAYS 가 숫자일 때만 잘라낸다) */
function feedMerge_(oldItems, fresh, windowEnd) {
  var cutoff = FEED_KEEP_DAYS ? feedShift_(FEED_KEEP_DAYS) : '';
  var merged = [];
  var kept = 0;
  for (var i = 0; i < oldItems.length; i++) {
    var it = oldItems[i];
    if (!it || !it.url || !it.date) continue;
    if (it.date >= fresh.from && it.date <= windowEnd) continue; // 창 안은 시트 값으로 대체
    if (it.date < cutoff) continue;                             // 보관 기간을 정했을 때만 뺀다
    merged.push(it);
    kept++;
  }
  var seen = {};
  for (var j = 0; j < merged.length; j++) seen[merged[j].url] = 1;
  var added = 0;
  for (var k = 0; k < fresh.items.length; k++) {
    var f = fresh.items[k];
    if (seen[f.url]) continue;
    merged.push(f);
    added++;
  }
  merged.sort(function (a, b) {
    if (a.date !== b.date) return a.date < b.date ? -1 : 1;
    if (a.source !== b.source) return a.source < b.source ? -1 : 1;
    if (a.cafe !== b.cafe) return a.cafe < b.cafe ? -1 : 1;
    return a.url < b.url ? -1 : a.url > b.url ? 1 : 0;
  });
  return { items: merged, kept: kept, added: added, cutoff: cutoff };
}

/** 실행 본체: 피드 갱신 → 커밋. 커밋이 필요 없으면 아무것도 하지 않는다. */
function syncCafeFeedToGitHub() {
  var props = PropertiesService.getScriptProperties();
  var token = feedToken_();
  var fresh = collectCafeFeed(FEED_WINDOW_DAYS);
  var remote = feedGetRemote_(token);
  var oldItems = remote.payload.items || [];

  var merged = feedMerge_(oldItems, fresh, feedShift_(0));
  if (!merged.items.length) throw new Error('합칠 항목이 없습니다. 중단.');
  if (oldItems.length > 1000 && merged.items.length < oldItems.length * 0.75) {
    throw new Error('합친 결과가 기존(' + oldItems.length + '건)의 75% 미만(' + merged.items.length +
                    '건) — 이상 징후라 커밋하지 않고 중단');
  }

  var dates = merged.items.map(function (x) { return x.date; }).sort();
  var payload = {
    updated_at: Utilities.formatDate(new Date(), 'Asia/Seoul', "yyyy-MM-dd'T'HH:mm:ssZ"),
    range: { from: dates[0], to: dates[dates.length - 1] },
    count: merged.items.length,
    items: merged.items
  };
  var text = JSON.stringify(payload);
  var same = JSON.stringify(oldItems) === JSON.stringify(merged.items);
  if (same) {
    var skipStamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss');
    props.setProperty(FEED_LAST_KEY, skipStamp + ' / 변경 없음 / ' + merged.items.length + '건');
    console.log('변경 없음(' + merged.items.length + '건) — 커밋하지 않았습니다. ' + skipStamp);
    return { committed: false, count: merged.items.length };
  }

  var body = {
    message: 'Sync cafe feed from sheets (' + Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd') + ')',
    content: Utilities.base64Encode(text, Utilities.Charset.UTF_8),
    branch: GH_REF
  };
  if (remote.sha) body.sha = remote.sha;

  var res = UrlFetchApp.fetch(feedContentsUrl_(), {
    method: 'put',
    contentType: 'application/json',
    headers: feedHeaders_(token),
    payload: JSON.stringify(body),
    muteHttpExceptions: true
  });
  var code = res.getResponseCode();
  var stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss');
  if (code !== 200 && code !== 201) {
    props.setProperty(FEED_LAST_KEY, stamp + ' / 실패 ' + code);
    throw new Error('feed 커밋 실패 (' + code + '): ' + res.getContentText());
  }
  var commit = JSON.parse(res.getContentText()).commit;
  var sha = commit && commit.sha ? commit.sha.slice(0, 7) : '?';
  props.setProperty(FEED_LAST_KEY, stamp + ' / 커밋 ' + sha + ' / ' + merged.items.length + '건');
  console.log('feed 커밋 ' + sha + ' · ' + merged.items.length + '건 (신규 ' + merged.added +
              ' · 유지 ' + merged.kept + ' · 창내 교체 ' + fresh.items.length + ') · ' + text.length + ' bytes · ' + stamp);
  return { committed: true, sha: sha, count: merged.items.length, added: merged.added, kept: merged.kept,
           replaced: fresh.items.length, bytes: text.length };
}

/** GH_TOKEN 권한·읽기 확인용 (커밋하지 않는다) */
function testCafeFeed_() {
  var token = feedToken_();
  var repo = UrlFetchApp.fetch('https://api.github.com/repos/' + GH_OWNER + '/' + GH_REPO, {
    method: 'get', headers: feedHeaders_(token), muteHttpExceptions: true
  });
  var repoJson = {};
  try { repoJson = JSON.parse(repo.getContentText()); } catch (e) {}
  var perms = repoJson.permissions || {};
  console.log('repo ' + repo.getResponseCode() + ' · push=' + perms.push + ' · admin=' + perms.admin);
  var remote = feedGetRemote_(token);
  console.log('원격 feed: sha=' + (remote.sha || '없음') + ' · ' + (remote.payload.items || []).length + '건');
  var fresh = collectCafeFeed(FEED_WINDOW_DAYS);
  var merged = feedMerge_(remote.payload.items || [], fresh, feedShift_(0));
  console.log('합치면 ' + merged.items.length + '건 (신규 ' + merged.added + ' · 유지 ' + merged.kept +
              ' · 창내 ' + fresh.items.length + ') · 컷오프 ' + (merged.cutoff || '없음(전체 유지)'));
  return { push: perms.push, sha: remote.sha, existing: (remote.payload.items || []).length,
           merged: merged.items.length, added: merged.added };
}

/** 최초 1회: 매주 월요일 09:10 KST 피드 갱신 트리거 (중복 없이) */
function setupCafeFeedTrigger() {
  var existing = ScriptApp.getProjectTriggers();
  for (var i = 0; i < existing.length; i++) {
    if (existing[i].getHandlerFunction() === 'syncCafeFeedToGitHub') ScriptApp.deleteTrigger(existing[i]);
  }
  var t = ScriptApp.newTrigger('syncCafeFeedToGitHub')
    .timeBased()
    .onWeekDay(ScriptApp.WeekDay.MONDAY)
    .atHour(9)
    .nearMinute(10)
    .create();
  console.log('주 1회 피드 트리거: ' + t.getUniqueId() + ' | ' + Session.getScriptTimeZone());
  return t.getUniqueId();
}

function cafeFeedStatus_() {
  var props = PropertiesService.getScriptProperties();
  var out = { lastSync: props.getProperty(FEED_LAST_KEY), triggers: [] };
  var triggers = ScriptApp.getProjectTriggers();
  for (var i = 0; i < triggers.length; i++) {
    if (triggers[i].getHandlerFunction() === 'syncCafeFeedToGitHub') {
      out.triggers.push(triggers[i].getUniqueId() + ' / ' + triggers[i].getEventType());
    }
  }
  console.log(JSON.stringify(out));
  return out;
}

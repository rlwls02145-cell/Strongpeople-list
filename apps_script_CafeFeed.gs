/**
 * 카페 발행이력 피드 → GitHub `data/cafe_feed.json`(최근 6개월) + `data/cafe_feed_archive.json`(그 이전) 주 1회 자동 갱신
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
 *     → 최근 183일은 cafe_feed.json, 그 이전은 cafe_feed_archive.json 으로 나눠
 *       내용이 바뀐 파일만 Contents API 로 커밋 (아카이브 먼저)
 *   주 1회 시간 트리거(setupCafeFeedTrigger)가 위 함수를 부른다.
 *   트리거 등록은 최초 1회 수동 실행. 이후에는 계속 돈다.
 *
 * 비밀값: 프로젝트 설정 > 스크립트 속성 > GH_TOKEN (기존 값 그대로 사용)
 *   Contents: Read and write 가 있어야 커밋된다. 없으면 실행 로그에 403 이 남는다.
 */

var FEED_PATH = 'data/cafe_feed.json';
var FEED_ARCHIVE_PATH = 'data/cafe_feed_archive.json';
var FEED_RECENT_DAYS = 183; // 이보다 오래된 글은 아카이브 파일로 옮긴다(삭제 아님)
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
    out.push({ date: date, source: 'cafe_day', cafe: feedClean_(r[3]),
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
      out.push({ date: date, source: 'cafe_night', cafe: feedClean_(r[4]),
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

function feedContentsUrl_(path) {
  return 'https://api.github.com/repos/' + GH_OWNER + '/' + GH_REPO + '/contents/' + path;
}

/** 저장소에 있는 파일 1개 (없으면 빈 뼈대 · missing=true)
 *  Contents API 는 1MB 넘는 파일의 본문을 주지 않는다(content=''/encoding=none).
 *  그래서 sha 는 Contents API 에서, 본문은 그 sha 의 blob(100MB까지)에서 받는다. raw 주소는 캐시가 남아
 *  직전 커밋 전 내용을 줄 수 있어 쓰지 않는다. 본문을 못 읽으면 덮어쓰지 않고 멈춘다. */
function feedGetRemote_(token, path) {
  var meta = UrlFetchApp.fetch(feedContentsUrl_(path) + '?ref=' + GH_REF, {
    method: 'get', headers: feedHeaders_(token), muteHttpExceptions: true
  });
  var code = meta.getResponseCode();
  if (code === 404) return { sha: '', payload: { items: [] }, missing: true };
  if (code !== 200) throw new Error(path + ' 조회 실패 (' + code + '): ' + meta.getContentText());
  var sha = JSON.parse(meta.getContentText()).sha;

  var headers = feedHeaders_(token);
  headers.Accept = 'application/vnd.github.raw+json';
  var raw = UrlFetchApp.fetch('https://api.github.com/repos/' + GH_OWNER + '/' + GH_REPO + '/git/blobs/' + sha,
                              { method: 'get', headers: headers, muteHttpExceptions: true });
  if (raw.getResponseCode() !== 200) {
    throw new Error(path + ' 본문 조회 실패 (' + raw.getResponseCode() + ') — 덮어쓰지 않고 중단');
  }
  var payload;
  try { payload = JSON.parse(raw.getContentText()); } catch (e) {
    throw new Error(path + ' 본문 JSON 해석 실패 — 덮어쓰지 않고 중단: ' + e);
  }
  if (!payload || !payload.items) throw new Error(path + ' 본문에 items 가 없습니다 — 덮어쓰지 않고 중단');
  return { sha: sha, payload: payload, missing: false };
}

/** 최근 피드 + 과거 아카이브를 함께 읽는다 */
function feedGetAll_(token) {
  var recent = feedGetRemote_(token, FEED_PATH);
  var archive = feedGetRemote_(token, FEED_ARCHIVE_PATH);
  if (archive.missing && recent.payload.archive) {
    throw new Error('피드에는 아카이브가 있다고 적혀 있는데 ' + FEED_ARCHIVE_PATH + ' 가 없습니다 — 덮어쓰지 않고 중단');
  }
  return { recent: recent, archive: archive,
           items: (recent.payload.items || []).concat(archive.payload.items || []) };
}

/** 날짜 기준으로 최근분 / 과거분을 나눈다 (순서 유지) */
function feedSplit_(items) {
  var cutoff = feedShift_(FEED_RECENT_DAYS);
  var recent = [], archive = [];
  for (var i = 0; i < items.length; i++) (items[i].date >= cutoff ? recent : archive).push(items[i]);
  return { recent: recent, archive: archive, cutoff: cutoff };
}

function feedRange_(items) {
  return { from: items.length ? items[0].date : '', to: items.length ? items[items.length - 1].date : '' };
}

/** 파일 1개 커밋 → 커밋 sha(7자) */
function feedPut_(token, path, remoteSha, payload) {
  var text = JSON.stringify(payload);
  var body = {
    message: 'Sync cafe feed from sheets (' + Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd') + ') ' + path,
    content: Utilities.base64Encode(text, Utilities.Charset.UTF_8),
    branch: GH_REF
  };
  if (remoteSha) body.sha = remoteSha;

  var res = UrlFetchApp.fetch(feedContentsUrl_(path), {
    method: 'put',
    contentType: 'application/json',
    headers: feedHeaders_(token),
    payload: JSON.stringify(body),
    muteHttpExceptions: true
  });
  var code = res.getResponseCode();
  if (code !== 200 && code !== 201) {
    var stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss');
    PropertiesService.getScriptProperties().setProperty(FEED_LAST_KEY, stamp + ' / 실패 ' + code + ' ' + path);
    throw new Error(path + ' 커밋 실패 (' + code + '): ' + res.getContentText());
  }
  var commit = JSON.parse(res.getContentText()).commit;
  var sha = commit && commit.sha ? commit.sha.slice(0, 7) : '?';
  console.log(path + ' 커밋 ' + sha + ' · ' + payload.count + '건 · ' + text.length + ' chars');
  return sha;
}

/** 30일 구간만 새 값으로 바꾸고 나머지 기존 항목은 전부 남긴 목록 (FEED_KEEP_DAYS 가 숫자일 때만 잘라낸다) */
function feedMerge_(oldItems, fresh, windowEnd) {
  var cutoff = FEED_KEEP_DAYS ? feedShift_(FEED_KEEP_DAYS) : '';
  var merged = [];
  var seen = {};
  var kept = 0;
  for (var i = 0; i < oldItems.length; i++) {
    var it = oldItems[i];
    if (!it || !it.url || !it.date) continue;
    if ('brand' in it) delete it.brand;                          // 업체명 필드는 공개 피드에 넣지 않는다
    if (it.date >= fresh.from && it.date <= windowEnd) continue; // 창 안은 시트 값으로 대체
    if (it.date < cutoff) continue;                             // 보관 기간을 정했을 때만 뺀다
    if (seen[it.url]) continue;                                 // 두 파일에 겹친 URL 은 한 번만
    seen[it.url] = 1;
    merged.push(it);
    kept++;
  }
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

/** 실행 본체: 피드 갱신 → 최근분·과거분 분리 → 바뀐 파일만 커밋 */
function syncCafeFeedToGitHub() {
  var props = PropertiesService.getScriptProperties();
  var token = feedToken_();
  var fresh = collectCafeFeed(FEED_WINDOW_DAYS);
  var remote = feedGetAll_(token);
  var oldItems = remote.items;

  var merged = feedMerge_(oldItems, fresh, feedShift_(0));
  if (!merged.items.length) throw new Error('합칠 항목이 없습니다. 중단.');
  if (oldItems.length > 1000 && merged.items.length < oldItems.length * 0.75) {
    throw new Error('합친 결과가 기존(' + oldItems.length + '건)의 75% 미만(' + merged.items.length +
                    '건) — 이상 징후라 커밋하지 않고 중단');
  }

  var split = feedSplit_(merged.items);
  var oldArchive = (remote.archive.payload.items || []).length;
  if (oldArchive > 500 && split.archive.length < oldArchive * 0.9) {
    throw new Error('아카이브가 기존(' + oldArchive + '건)의 90% 미만(' + split.archive.length +
                    '건) — 이상 징후라 커밋하지 않고 중단');
  }
  var now = Utilities.formatDate(new Date(), 'Asia/Seoul', "yyyy-MM-dd'T'HH:mm:ssZ");
  var info = null;   // 최근 피드에 적어 두는 아카이브 요약 (사내 검색 화면이 파일 유무를 이 값으로 안다)
  if (split.archive.length) {
    var r = feedRange_(split.archive);
    info = { count: split.archive.length, from: r.from, to: r.to };
  }
  var archiveChanged = !!split.archive.length &&
    JSON.stringify(remote.archive.payload.items || []) !== JSON.stringify(split.archive);
  var recentChanged = JSON.stringify(remote.recent.payload.items || []) !== JSON.stringify(split.recent) ||
    JSON.stringify(remote.recent.payload.archive || null) !== JSON.stringify(info);

  var commits = [];
  // 아카이브를 먼저 올린다. 중간에 실패해도 옮기려던 글은 최근 피드에 그대로 남는다.
  if (archiveChanged) {
    commits.push(feedPut_(token, FEED_ARCHIVE_PATH, remote.archive.sha, {
      updated_at: now, range: feedRange_(split.archive), count: split.archive.length, items: split.archive
    }));
  }
  if (recentChanged) {
    var payload = { updated_at: now, range: feedRange_(split.recent), count: split.recent.length, items: split.recent };
    if (info) payload.archive = info;
    commits.push(feedPut_(token, FEED_PATH, remote.recent.sha, payload));
  }

  var stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss');
  var sizes = '최근 ' + split.recent.length + ' · 과거 ' + split.archive.length + '건';
  props.setProperty(FEED_LAST_KEY, stamp + ' / ' + (commits.length ? '커밋 ' + commits.join(',') : '변경 없음') + ' / ' + sizes);
  console.log((commits.length ? '커밋 ' + commits.join(',') : '변경 없음 — 커밋하지 않았습니다') + ' · ' + sizes +
              ' (신규 ' + merged.added + ' · 유지 ' + merged.kept + ' · 창내 교체 ' + fresh.items.length + ') · ' + stamp);
  return { committed: commits.length > 0, commits: commits, count: merged.items.length,
           recent: split.recent.length, archived: split.archive.length,
           added: merged.added, kept: merged.kept, replaced: fresh.items.length };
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
  var remote = feedGetAll_(token);
  console.log('원격 피드: sha=' + (remote.recent.sha || '없음') + ' · ' + (remote.recent.payload.items || []).length +
              '건 / 아카이브 sha=' + (remote.archive.sha || '없음') + ' · ' + (remote.archive.payload.items || []).length + '건');
  var fresh = collectCafeFeed(FEED_WINDOW_DAYS);
  var merged = feedMerge_(remote.items, fresh, feedShift_(0));
  var split = feedSplit_(merged.items);
  console.log('합치면 ' + merged.items.length + '건 (최근 ' + split.recent.length + ' · 과거 ' + split.archive.length +
              ' · 신규 ' + merged.added + ' · 창내 ' + fresh.items.length + ') · 분리 기준일 ' + split.cutoff);
  return { push: perms.push, sha: remote.recent.sha, existing: remote.items.length,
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

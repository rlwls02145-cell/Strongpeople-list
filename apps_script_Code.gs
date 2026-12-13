/**
 * (주)강한사람들 단가표 → GitHub Pages(data.json) 자동 반영 스크립트
 * 독립형 Apps Script (시트 탭 보호와 무관하게 시트 ID로 직접 읽기)
 */

const SHEET_ID     = '1xXx0xDj4ri0iQXWkO5F6FxmNpOzcugdpw23aRFnbLpE';
const SHEET_NAME   = '핫딜,커뮤니티단가는 해당탭만 적용됩니다';
const GITHUB_OWNER = 'rlwls02145-cell';
const GITHUB_REPO  = 'Strongpeople-list';
const TARGET_FILE  = 'data.json';

function parseWon_(v) {
  const num = Number(String(v || '').replace(/[^\d]/g, ''));
  return isNaN(num) ? 0 : num;
}

function syncPriceListToGitHub() {
  const ss = SpreadsheetApp.openById(SHEET_ID);
  const sheet = ss.getSheetByName(SHEET_NAME);
  if (!sheet) throw new Error('시트를 찾을 수 없습니다: ' + SHEET_NAME);

  const token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('프로젝트 설정 > 스크립트 속성에 GITHUB_TOKEN을 등록해 주세요.');

  const values = sheet.getDataRange().getDisplayValues();
  const rich   = sheet.getDataRange().getRichTextValues();

  const blocks = [];
  for (let r = 0; r < Math.min(values.length, 30); r++) {
    for (let c = 0; c < values[r].length; c++) {
      if (String(values[r][c]).trim() === '단가') {
        blocks.push({ headerRow: r, priceCol: c });
      }
    }
  }
  if (blocks.length < 3) throw new Error('단가표 3개 블록을 찾지 못했습니다.');

  function readSection(headerInfo) {
    const r0 = headerInfo.headerRow;
    const rowHdr = values[r0];
    const gradeCol = headerInfo.priceCol - 1;
    let nameCol = -1, boardCol = -1, urlCol = -1, memCol = -1;
    for (let c = headerInfo.priceCol + 1; c < Math.min(rowHdr.length, headerInfo.priceCol + 8); c++) {
      const h = String(rowHdr[c] || '').replace(/\s+/g, '');
      if (!h) break;
      if (h.includes('카페명') || h.includes('커뮤니티') || h.includes('채널명')) nameCol = c;
      else if (h.includes('게시판') || h.includes('카테고리')) boardCol = c;
      else if (h.includes('링크') || h.includes('URL') || h.includes('주소')) urlCol = c;
      else if (h.includes('회원')) memCol = c;
    }
    const rows = [];
    let idx = 1;
    for (let r = r0 + 1; r < values.length; r++) {
      const g = String(values[r][gradeCol] || '').trim();
      const p = parseWon_(values[r][headerInfo.priceCol]);
      const n = nameCol >= 0 ? String(values[r][nameCol] || '').trim() : '';
      if (!n || p <= 0) continue;
      const b = boardCol >= 0 ? String(values[r][boardCol] || '-').trim() : '';
      const m = memCol >= 0 ? String(values[r][memCol] || '-').trim() : '-';
      let u = '';
      if (urlCol >= 0) {
        const rt = rich[r][urlCol];
        u = (rt && rt.getLinkUrl()) ? rt.getLinkUrl() : String(values[r][urlCol] || '').trim();
        if (!/^https?:\/\//i.test(u)) u = '';
      }
      rows.push([idx++, g || '기타', p, n, b, u, m]);
    }
    return rows;
  }

  const payload = {
    cafe_hotdeal: readSection(blocks[0]),
    comm_hotdeal: readSection(blocks[1]),
    comm_general: readSection(blocks[2])
  };

  const jsonStr = JSON.stringify(payload, null, 2);
  const apiUrl = 'https://api.github.com/repos/' + GITHUB_OWNER + '/' + GITHUB_REPO + '/contents/' + TARGET_FILE;
  const headers = {
    'Authorization': 'Bearer ' + token,
    'Accept': 'application/vnd.github+json',
    'X-GitHub-Api-Version': '2022-11-28'
  };

  let sha = '';
  const getRes = UrlFetchApp.fetch(apiUrl, { method: 'get', headers: headers, muteHttpExceptions: true });
  if (getRes.getResponseCode() === 200) {
    sha = JSON.parse(getRes.getContentText()).sha || '';
  }

  const body = {
    message: 'Sync price list from Google Sheet (' + Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm') + ')',
    content: Utilities.base64Encode(jsonStr, Utilities.Charset.UTF_8),
    branch: 'main'
  };
  if (sha) body.sha = sha;

  const putRes = UrlFetchApp.fetch(apiUrl, {
    method: 'put',
    headers: headers,
    contentType: 'application/json',
    payload: JSON.stringify(body),
    muteHttpExceptions: true
  });

  Logger.log('GitHub PUT status: ' + putRes.getResponseCode());
  if (putRes.getResponseCode() !== 200 && putRes.getResponseCode() !== 201) {
    throw new Error('GitHub 오류 (' + putRes.getResponseCode() + '): ' + putRes.getContentText());
  }
}

/**
 * references_data.json 에 새 레퍼런스만 덧붙인다(기존 건은 그대로).
 * newItems: [{tab:'cafe', group:'🏥 병의원', n:'업체명', k:'품목', t:'후기형', u:'https://...'}]
 */
function appendReferencesToGitHub(newItems) {
  const token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('스크립트 속성에 GITHUB_TOKEN을 등록해 주세요.');
  const api = 'https://api.github.com/repos/' + GITHUB_OWNER + '/' + GITHUB_REPO + '/contents/references_data.json';
  const headers = { Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json' };
  const cur = JSON.parse(UrlFetchApp.fetch(api + '?ref=main', { headers: headers }).getContentText());
  const data = JSON.parse(Utilities.newBlob(Utilities.base64Decode(cur.content.replace(/\n/g, ''))).getDataAsString('UTF-8'));
  const key = u => String(u || '').replace(/\/$/, '');
  const seen = {};
  Object.keys(data).forEach(t => data[t].forEach(g => g.rows.forEach(r => { seen[key(r.u)] = true; })));
  let added = 0;
  (newItems || []).forEach(it => {
    if (!/^https?:\/\//.test(it.u || '') || seen[key(it.u)] || !data[it.tab] || !it.n || !it.group) return;
    let g = data[it.tab].filter(x => x.label === it.group)[0];
    if (!g) { g = { label: it.group, rows: [] }; data[it.tab].push(g); }
    g.rows.push({ n: it.n, k: it.k || '', t: it.t || '', u: it.u });
    seen[key(it.u)] = true;
    added++;
  });
  if (!added) return 0;
  UrlFetchApp.fetch(api, {
    method: 'put', headers: headers, contentType: 'application/json',
    payload: JSON.stringify({ message: 'Add ' + added + ' references', sha: cur.sha, branch: 'main',
      content: Utilities.base64Encode(JSON.stringify(data, null, 1), Utilities.Charset.UTF_8) })
  });
  return added;
}

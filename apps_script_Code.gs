/**
 * (주)강한사람들 단가표 → GitHub Pages(data.json) 자동 반영 스크립트
 *
 * [최초 1회 설정]
 * 1. 시트 상단 메뉴 [확장 프로그램] → [Apps Script] 에 이 코드를 붙여넣고 저장
 * 2. 왼쪽 톱니바퀴(프로젝트 설정) → [스크립트 속성]에 아래 1개 추가:
 *    - 속성: GITHUB_TOKEN
 *    - 값: GitHub Fine-grained Token (Strongpeople-list 저장소 Contents: Read & write 권한)
 * 3. 상단 실행 버튼으로 onOpen() 한 번 실행해 권한 승인 후 시트 새로고침
 *    → 시트 상단 메뉴에 [📌 단가표 웹 반영] 메뉴가 생깁니다!
 */

const GITHUB_OWNER = 'rlwls02145-cell';
const GITHUB_REPO  = 'Strongpeople-list';
const TARGET_FILE  = 'data.json';
const SHEET_NAME   = '핫딜,커뮤니티단가는 해당탭만 적용됩니다';

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('📌 단가표 웹 반영')
    .addItem('지금 웹페이지에 반영하기', 'syncPriceListToGitHub')
    .addToUi();
}

function parseWon_(v) {
  const num = Number(String(v || '').replace(/[^\d]/g, ''));
  return isNaN(num) ? 0 : num;
}

function syncPriceListToGitHub() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(SHEET_NAME);
  if (!sheet) {
    SpreadsheetApp.getUi().alert('시트를 찾을 수 없습니다: ' + SHEET_NAME);
    return;
  }

  const token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!token) {
    SpreadsheetApp.getUi().alert('스크립트 속성에 GITHUB_TOKEN을 먼저 등록해 주세요.');
    return;
  }

  const values = sheet.getDataRange().getDisplayValues();
  const rich   = sheet.getDataRange().getRichTextValues();

  // 시트 내 3개 블록의 헤더 행("구분" + "단가") 자동 탐색
  const blocks = [];
  for (let r = 0; r < Math.min(values.length, 30); r++) {
    for (let c = 0; c < values[r].length; c++) {
      if (String(values[r][c]).trim() === '단가') {
        blocks.push({ headerRow: r, priceCol: c });
      }
    }
  }

  // 블록 순서: 0=카페 핫딜, 1=커뮤니티 핫딜, 2=커뮤니티 일반배포
  function extractBlock(startCol, hasBoardCol, gradeColOffset, priceColOffset, nameColOffset, boardColOffset, urlColOffset, memColOffset) {
    const out = [];
    let no = 1;
    for (let r = 0; r < values.length; r++) {
      const name = String(values[r][startCol + nameColOffset] || '').trim();
      const price = parseWon_(values[r][startCol + priceColOffset]);
      const grade = String(values[r][startCol + gradeColOffset] || '').trim();
      if (!name || price <= 0 || name === '카페명' || name === '커뮤니티명' || name === '채널명') continue;
      if (!grade || grade === '구분' || grade === '등급') continue;

      const board = hasBoardCol ? String(values[r][startCol + boardColOffset] || '-').trim() : '';
      const members = String(values[r][startCol + memColOffset] || '-').trim();
      let url = '';
      if (urlColOffset !== null) {
        const cellRich = rich[r][startCol + urlColOffset];
        url = (cellRich && cellRich.getLinkUrl()) ? cellRich.getLinkUrl() : String(values[r][startCol + urlColOffset] || '').trim();
        if (!/^https?:\/\//i.test(url)) url = '';
      }
      out.push([no++, grade, price, name, board, url, members]);
    }
    return out;
  }

  // 헤더 행에서 각 블록의 시작 열 자동 감지
  const cafeHeader = blocks[0];
  const chotHeader = blocks[1];
  const cgenHeader = blocks[2];

  if (!cafeHeader || !chotHeader || !cgenHeader) {
    SpreadsheetApp.getUi().alert('시트에서 3개 단가표 블록을 찾지 못했습니다. 열 구성을 확인해 주세요.');
    return;
  }

  // 각 블록은 [구분, 단가, 채널명, (게시판), 링크/회원수...] 구조로 파싱
  function readSection(headerInfo) {
    const r0 = headerInfo.headerRow;
    const rowHdr = values[r0];
    // 단가 열 기준으로 왼쪽 1~2칸에서 구분 열, 오른쪽에서 이름/게시판/링크/회원수 열 찾기
    let gradeCol = headerInfo.priceCol - 1;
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
    cafe_hotdeal: readSection(cafeHeader),
    comm_hotdeal: readSection(chotHeader),
    comm_general: readSection(cgenHeader)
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

  if (putRes.getResponseCode() === 200 || putRes.getResponseCode() === 201) {
    SpreadsheetApp.getUi().alert(
      '웹페이지 반영 요청 완료!\n' +
      '카페 핫딜 ' + payload.cafe_hotdeal.length + '건 / ' +
      '커뮤니티 핫딜 ' + payload.comm_hotdeal.length + '건 / ' +
      '일반배포 ' + payload.comm_general.length + '건\n' +
      '(약 30초~1분 뒤 고정 웹 주소에 반영됩니다.)'
    );
  } else {
    SpreadsheetApp.getUi().alert('오류 발생 (' + putRes.getResponseCode() + '):\n' + putRes.getContentText());
  }
}

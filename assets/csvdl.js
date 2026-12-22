/* 엑셀 내려받기 공통 도우미 — index · press · cafe 에서 쓴다.
   window.spCsv(파일명앞부분, 머리글[], 행[][])  → 서식 있는 .xlsx 를 내려받는다(window.spXlsx).
   ExcelJS 는 버튼을 처음 누를 때만 불러오고, 불러오지 못하면 CSV(UTF-8 BOM, 줄바꿈 CRLF)로 대신 내려받는다.
   서버로 아무것도 보내지 않고, 브라우저에 이미 떠 있는 데이터만 파일로 만든다. */
(function () {
  'use strict';
  var st = document.createElement('style');
  st.textContent = '.csvbtn{display:inline-flex;align-items:center;gap:5px;min-height:34px;padding:0 12px;border:1px solid currentColor;border-radius:8px;background:transparent;color:inherit;font:inherit;font-size:12.5px;font-weight:650;letter-spacing:-.02em;cursor:pointer;white-space:nowrap;opacity:.82;transition:opacity .2s,transform .2s}.csvbtn:hover{opacity:1}.csvbtn:active{transform:scale(.97)}.csvbtn:focus-visible{outline:3px solid #1E6C78;outline-offset:2px}';
  document.head.appendChild(st);

  function cell(v) {
    if (v === null || v === undefined) return '';
    var s = String(v);
    /* 엑셀이 수식으로 읽는 시작 문자(= + @)는 앞에 작은따옴표를 붙여 막는다. 숫자는 그대로 둔다. */
    if (typeof v !== 'number' && /^[=+@]/.test(s)) s = "'" + s;
    if (typeof v !== 'number' && /^-/.test(s) && isNaN(Number(s))) s = "'" + s;
    if (/[",\r\n]/.test(s)) s = '"' + s.replace(/"/g, '""') + '"';
    return s;
  }
  function stamp() {
    var d = new Date(), p = function (n) { return (n < 10 ? '0' : '') + n; };
    return d.getFullYear() + p(d.getMonth() + 1) + p(d.getDate());
  }
  function save(blob, filename) {
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
  }
  function csv(name, head, rows) {
    var lines = [head.map(cell).join(',')];
    rows.forEach(function (r) { lines.push(r.map(cell).join(',')); });
    save(new Blob(['\uFEFF' + lines.join('\r\n') + '\r\n'], { type: 'text/csv;charset=utf-8' }), name + '_' + stamp() + '.csv');
  }

  var SRC = 'https://cdn.jsdelivr.net/npm/exceljs@4.4.0/dist/exceljs.min.js';
  var loading = null;
  function loadExcelJS() {
    if (window.ExcelJS) return Promise.resolve(window.ExcelJS);
    if (loading) return loading;
    loading = new Promise(function (ok, no) {
      var sc = document.createElement('script');
      var timer = setTimeout(fail, 10000);
      function fail() { clearTimeout(timer); loading = null; sc.remove(); no(new Error('exceljs load')); }
      sc.src = SRC;
      sc.onload = function () { clearTimeout(timer); if (window.ExcelJS) ok(window.ExcelJS); else fail(); };
      sc.onerror = fail;
      document.head.appendChild(sc);
    });
    return loading;
  }

  /* 한글·전각은 2칸으로 센다 */
  function width(v) {
    var s = typeof v === 'number' ? v.toLocaleString('en-US') : String(v), n = 0;
    for (var i = 0; i < s.length; i++) n += s.charCodeAt(i) >= 0x1100 ? 2 : 1;
    return n;
  }
  var NUMCOL = /단가|금액|가격|회원수/;
  function value(v, title) {
    if (v === null || v === undefined) return '';
    if (typeof v === 'number') return v;
    var s = String(v);
    if (NUMCOL.test(title) && /^(\d+|\d{1,3}(,\d{3})+)$/.test(s)) return Number(s.replace(/,/g, ''));
    return s;
  }
  function fill(argb) { return { type: 'pattern', pattern: 'solid', fgColor: { argb: argb } }; }

  function build(ExcelJS, o) {
    var wb = new ExcelJS.Workbook(), n = o.head.length;
    var ws = wb.addWorksheet('목록', { views: [{ state: 'frozen', xSplit: 0, ySplit: 2, topLeftCell: 'A3' }] });
    var thin = { style: 'thin', color: { argb: 'FFDDE1E6' } };
    var border = { top: thin, left: thin, bottom: thin, right: thin };
    var widths = o.head.map(width);

    ws.addRow([o.title]);
    ws.mergeCells(1, 1, 1, n);
    ws.getRow(1).height = 28;
    var t = ws.getCell(1, 1);
    t.fill = fill('FFE6F4F6');
    t.font = { bold: true, size: 13, color: { argb: 'FF12233D' } };
    t.alignment = { vertical: 'middle' };

    ws.addRow(o.head);
    ws.getRow(2).height = 24;
    for (var c = 1; c <= n; c++) {
      var h = ws.getCell(2, c);
      h.fill = fill('FF12233D');
      h.font = { bold: true, color: { argb: 'FFFFFFFF' } };
      h.alignment = { vertical: 'middle', horizontal: 'center' };
      h.border = border;
    }

    o.rows.forEach(function (r, i) {
      var vals = o.head.map(function (title, k) { return value(r[k], title); });
      var row = ws.addRow(vals);
      row.height = 22;
      vals.forEach(function (v, k) {
        var x = row.getCell(k + 1);
        widths[k] = Math.max(widths[k], width(v));
        x.border = border;
        x.alignment = { vertical: 'middle' };
        if (i % 2 === 1) x.fill = fill('FFF7FAFB');
        if (typeof v === 'number') x.numFmt = '#,##0';
        else if (/^https?:\/\/\S+$/.test(v)) {
          x.value = { text: v, hyperlink: v };
          x.font = { color: { argb: 'FF0563C1' }, underline: true };
        }
      });
    });
    widths.forEach(function (w, k) { ws.getColumn(k + 1).width = Math.min(48, Math.max(10, w + 2)); });
    ws.autoFilter = { from: { row: 2, column: 1 }, to: { row: o.rows.length + 2, column: n } };
    return wb.xlsx.writeBuffer();
  }

  var busy = false;
  /* opts: { name: 파일명앞부분, title: 1행 제목(생략 가능), head: [], rows: [[]] } */
  window.spXlsx = function (o) {
    if (busy) return Promise.resolve();
    busy = true;
    var title = o.title || o.name.replace(/_/g, ' ');
    return loadExcelJS().then(function (ExcelJS) {
      return build(ExcelJS, { title: title, head: o.head, rows: o.rows });
    }).then(function (buf) {
      save(new Blob([buf], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }), o.name + '_' + stamp() + '.xlsx');
    }).catch(function (e) {
      if (window.console) console.warn('xlsx 생성 실패, CSV 로 내려받습니다:', e && e.message);
      csv(o.name, o.head, o.rows);
    }).then(function () { busy = false; });
  };
  window.spCsv = function (name, head, rows) {
    window.spXlsx({ name: name, head: head, rows: rows });
    return rows.length;
  };
})();

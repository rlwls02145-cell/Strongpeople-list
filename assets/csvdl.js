/* 엑셀(CSV) 내려받기 공통 도우미 — index · press · cafe 에서 쓴다.
   window.spCsv(파일명앞부분, 머리글[], 행[][])  → 엑셀에서 바로 열리는 CSV(UTF-8 BOM, 줄바꿈 CRLF)를 내려받는다.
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
  window.spCsv = function (name, head, rows) {
    var lines = [head.map(cell).join(',')];
    rows.forEach(function (r) { lines.push(r.map(cell).join(',')); });
    var blob = new Blob(['﻿' + lines.join('\r\n') + '\r\n'], { type: 'text/csv;charset=utf-8' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = name + '_' + stamp() + '.csv';
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
    return rows.length;
  };
})();

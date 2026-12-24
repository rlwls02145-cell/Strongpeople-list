# -*- coding: utf-8 -*-
"""staff-cafe.html 탭 A [자동 세팅] 회귀 테스트 — 실제 요청 샘플 10건 + 보호 케이스.

staff-cafe.html 의 스크립트를 고치지 않고 그대로 node 에서 실행한다(DOM 은 최소 흉내, 데이터는 cafe_data.json,
사내 웹앱 호출은 응답 없음 처리 → 3계정 판정은 c[21] 대체 규칙). 설치할 것은 node 뿐이다.
"""
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

JS = r"""
const fs = require('fs'), vm = require('vm');
const [html, dataPath] = process.argv.slice(1);
const code = [...fs.readFileSync(html, 'utf8').matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]).join('\n;\n');
const data = JSON.parse(fs.readFileSync(dataPath, 'utf8'));
const els = {};
function el() {
  const e = { value: '', checked: false, innerHTML: '', textContent: '', disabled: false, dataset: {}, style: {}, options: [],
    classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } },
    addEventListener() {}, setAttribute() {}, getAttribute() { return null; }, removeAttribute() {}, focus() {}, click() {}, remove() {},
    appendChild(c) { this.options.push(c); return c; }, closest() { return null; },
    querySelector() { return this._q || (this._q = el()); }, querySelectorAll() { return []; } };
  return e;
}
const get = id => els[id] || (els[id] = el());
const store = () => { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem(k, v) { m[k] = String(v); }, removeItem(k) { delete m[k]; } }; };
const ctx = { console, URL, URLSearchParams, AbortController, TypeError, setTimeout, clearTimeout, setInterval() {}, clearInterval() {},
  document: { getElementById: get, querySelector: () => el(), querySelectorAll: () => [], createElement: el, addEventListener() {}, body: el() },
  location: { search: '', href: 'http://localhost/staff-cafe.html', hash: '' }, navigator: {},
  sessionStorage: store(), localStorage: store(), alert() {}, confirm: () => false, addEventListener() {},
  fetch: u => String(u).startsWith('cafe_data.json') ? Promise.resolve({ ok: true, json: () => Promise.resolve(data) }) : new Promise(() => {}) };
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(code, ctx);
const cases = JSON.parse(fs.readFileSync(0, 'utf8'));
setTimeout(() => {
  if (!ctx.__autoSet) { console.error('autoSet 을 찾지 못했습니다'); process.exit(2); }
  const out = cases.map(text => {
    ctx.__autoSet(text);
    const r = ctx.__last, rows = [];
    r.groups.forEach(g => rows.push(...g.upper, ...g.lower));
    return { vip: get('fVip').value, min: get('fMin').value, top: get('fTop').value, split: get('fSplit').checked, sort: get('fSort').value,
      q: get('q').value, kw: get('kw').value, msg: get('autoMsg').innerHTML.replace(/<[^>]*>/g, ''), total: r.total,
      cat: rows.map(c => [data.c1s[c[2]] || '', c[3] || '', c[0]]), mem: rows.map(c => +String(c[6] || 0).replace(/,/g, '') || 0),
      groups: r.groups.length };
  });
  process.stdout.write(JSON.stringify(out), () => process.exit(0));
}, 50);
"""


def req(cat, brand, vip, etc):
    return ('1. 카테고리 : %s\n2. 상품 브랜드 / 상품명 : %s\n3. vip 여부 : %s\n4. 기타 요청사항 : %s' % (cat, brand, vip, etc))


BASE = {'vip': 'all', 'min': '0', 'top': '0', 'split': False, 'sort': 'mem', 'q': '', 'kw': ''}
SENIOR_KW = None   # 프리셋이 넣는 카페명 키워드는 값 대신 '프리셋 …' 문구로 확인
MOM = lambda c: c[1] == '맘카페'
C1 = lambda *names: (lambda c: c[0] in names)
SUB = lambda name: (lambda c: c[1] == name)
CAR, TRIP, JOB = '자동차/자전거', '해외/국내여행', '직장인/업종/창업/취업'

# (이름, 원문, 기대값, 메시지에 있어야 할 말, 결과 카페 조건)
CASES = [
    ('#1 자동차', req('자동차', '미정', '포함', '회원수 내림차순'), {}, ['대카테고리 자동차'], C1(CAR)),
    ('#2 애견 카페', req('애견 카페', '강아지가방', '포함', '회원수 내림차순'), {}, ['세부 반려동물'], SUB('반려동물')),
    ('#3 맘카페+3040', req(', 맘카페 혹은 3040 연령대의 여성이 많은 카페로', '마사지베개', 'x ', '회원수 내림차순'),
     {'vip': 'vip'}, ['프리셋 맘카페', 'VIP·VVIP 제외', '미인식(직접 확인): 3040'], MOM),
    ('#4 전체+3개이상', req('전체', '미정', '제외', '회원수 내림차순 + 발행 가능 3개이상'),
     {'vip': 'vip', 'min': '3'}, ['VIP·VVIP 제외', '3계정 이상'], None),
    ('#5 시니어', req('시니어 ', '미정', '제외', '회원수 내림차순'), {'vip': 'vip', 'kw': SENIOR_KW}, ['프리셋 시니어'], None),
    ('#6 활발한 맘카페', req('활동이 활발한 맘카페나 구매가 잘 일어나는 맘카페 ', '어린이장갑이다 보니 3세 - 9세', '포함', '회원수 내림차순 '),
     {}, ['프리셋 맘카페'], MOM),
    ('#7 파주근처', req('파주, 파주근처 카페', '공룡파크 파주점', '제외', '회원수 내림차순 + 3계정 이상'),
     {'vip': 'vip', 'min': '3', 'q': '파주'}, ['지역 파주', '3계정 이상'], None),
    ('#8 맘 상위 50곳', req('맘 상위 50곳 ', '미정', '포함', '회원수 내림차순'), {'top': '50'}, ['프리셋 맘카페', '상위 50곳'], MOM),
    ('#9 2030+신혼 분류', req('2030 + 신혼', '미정', '제외', '회원수 내림차순 + 카테고리 별 분류'),
     {'vip': 'vip', 'split': True, 'kw': SENIOR_KW}, ['프리셋 2030+신혼', '카테고리별 시트'], None),
    ('#10 맘/여행/직장인/2040', req('맘카페 / 여행 / 직장인 / 2040', '미정', '포함', '회원수 내림차순'),
     {}, ['프리셋 맘카페', '대카테고리 여행', '대카테고리 직장인', '미인식(직접 확인): 2040'], lambda c: MOM(c) or c[0] in (TRIP, JOB)),
    ('보호 A 한 줄 원문', '1. 카테고리 : 맘카페 / 3. vip 여부 : vip제외 / 4. 기타 요청사항 : 3계정 이상, 서울',
     {'vip': 'vip', 'min': '3', 'q': '서울'}, ['프리셋 맘카페', '지역 서울'], MOM),
    ('보호 B 3개월·VIP 미포함 아님', req('맘카페', '미정', '포함', '회원수 내림차순, 최근 3개월'), {}, ['프리셋 맘카페'], MOM),
    ('유의어 강아지/고양이/펫', req('강아지 / 고양이 / 펫', '미정', '포함', '회원수 내림차순'), {}, ['세부 반려동물'], SUB('반려동물')),
    ('유의어 웨딩', req('웨딩 카페', '미정', '포함', '회원수 내림차순'), {}, ['세부 결혼'], SUB('결혼')),
    ('유의어 오토바이', req('오토바이', '미정', '포함', '회원수 내림차순'), {}, ['세부 바이크'], SUB('바이크')),
    ('유의어 차량', req('차량', '미정', '포함', '회원수 내림차순'), {}, ['세부 자동차'], SUB('자동차')),
    ('유의어 육아/출산', req('육아 / 출산', '미정', '포함', '회원수 내림차순'), {}, ['맘카페'], MOM),
    ('붙여쓴 애견카페', req('애견카페', '미정', '포함', '회원수 내림차순'), {}, ['세부 반려동물'], SUB('반려동물')),
    ('붙여쓴 애견카페+강아지/고양이', req('애견카페 / 강아지/고양이', '미정', '포함', '회원수 내림차순'), {}, ['세부 반려동물'], SUB('반려동물')),
    ('유의어 예신', req('예신', '미정', '포함', '회원수 내림차순'), {}, ['세부 결혼'], SUB('결혼')),
    ('유의어 육아맘', req('육아맘', '미정', '포함', '회원수 내림차순'), {}, ['맘카페'], MOM),
]

# 수식어·연령대·접속어가 카페명 키워드·지역 칸에 들어가면 안 된다
BANNED = ['전체', '혹은', '또는', '이나', '같이', '처럼', '활동이', '활발한', '구매가', '일어나는', '연령대', '여성이', '많은', '카페', '근처', '3040', '2040',
          '상품', '브랜드', '미정', '상위', '50곳']


# 요청 확정 건수(2026-12-23 cafe_data.json 기준). 시트 동기화로 발행 가능 수가 바뀌면 함께 고친다
COUNTS = {'#2 애견 카페': 32, '붙여쓴 애견카페': 32, '붙여쓴 애견카페+강아지/고양이': 32}
ONCE = {'붙여쓴 애견카페+강아지/고양이': '세부 반려동물'}   # 유의어가 겹쳐도 한 번만


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding='utf-8')
    node = shutil.which('node')
    if not node:
        print('FAIL node 가 없습니다')
        return 1
    p = subprocess.run([node, '-e', JS, os.path.join(ROOT, 'staff-cafe.html'), os.path.join(ROOT, 'cafe_data.json')],
                       input=json.dumps([c[1] for c in CASES]), capture_output=True, text=True, encoding='utf-8', timeout=120)
    if p.returncode:
        print('FAIL 실행 오류\n' + p.stderr[-2000:])
        return 1
    failed = 0
    for (name, _, exp, msgs, cond), r in zip(CASES, json.loads(p.stdout)):
        errs = []
        for k, v in dict(BASE, **exp).items():
            if v is not SENIOR_KW and r[k] != v:
                errs.append('%s=%r (기대 %r)' % (k, r[k], v))
        errs += ['메시지에 %r 없음' % m for m in msgs if m not in r['msg']]
        words = [w.strip() for w in (r['kw'] + ',' + r['q']).split(',')]
        errs += ['키워드·지역 칸에 %r' % w for w in words if any(w == b or (b != '카페' and b in w) for b in BANNED)]
        if name in COUNTS and r['total'] != COUNTS[name]:
            errs.append('%d곳 (기대 %d곳)' % (r['total'], COUNTS[name]))
        if name in ONCE and r['msg'].count(ONCE[name]) != 1:
            errs.append('%r %d회 (기대 1회)' % (ONCE[name], r['msg'].count(ONCE[name])))
        if not r['total']:
            errs.append('결과 0건')
        if cond:
            bad = [c[2] for c in r['cat'] if not cond(c)]
            if bad:
                errs.append('대상 밖 카페 %d곳 (예: %s)' % (len(bad), bad[0]))
        if not r['split'] and r['mem'] != sorted(r['mem'], reverse=True):
            errs.append('회원수 내림차순 아님')
        if r['top'] != '0' and r['total'] > 2 * int(r['top']):   # 상·하단 블록마다 N곳
            errs.append('상위 N곳 초과')
        failed += bool(errs)
        print('%s %s | %d곳 · vip=%s min=%s top=%s split=%d sort=%s q=%r kw=%r' % (
            'FAIL' if errs else 'PASS', name, r['total'], r['vip'], r['min'], r['top'], r['split'], r['sort'], r['q'],
            r['kw'] if len(r['kw']) < 40 else r['kw'][:37] + '…'))
        print('     ' + r['msg'])
        for e in errs:
            print('     ✗ ' + e)
    print('\n%d/%d PASS' % (len(CASES) - failed, len(CASES)))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())

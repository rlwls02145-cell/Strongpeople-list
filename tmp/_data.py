import json,sys,io
out=io.StringIO()
P=lambda *a:print(*a,file=out)
def L(c,h,b,t,p,bc=0,bt=0):
    x=[['카페 바이럴 디럭스',c,16000,'카페',c,16000],['카페 핫딜 디럭스',h,49000,'스탠다드 카페 핫딜',h,39000],['블로그 배포 2단계',b,25000,'스레드 단순 배포',b,23000],['스레드 배포',t,23000,'',0,0]]
    if p:x.append(['언론 PR(원고 작성 포함)',p,94000,'블로그 단순 배포',p,25000])
    if bc or bt:
        x[0][4]+=bc;x[3][3]='스레드 단순 배포';x[3][4]+=bt;x[3][5]=23000
    return x
P('[패키지 정본 — VAT 별도. 판매가/정가/할인율/상품별 건수]')
for price,l in ((50,L(5,5,5,5,0)),(150,L(45,10,10,10,0,15,5)),(200,L(50,10,10,20,0,35,30)),(500,L(110,30,35,35,5,90,75))):
    lst=sum(x[1]*x[2]+x[4]*x[5] for x in l);paid=sum(x[1] for x in l);gift=sum(x[4] for x in l)
    P(f'{price}만원: 정가 {lst:,}원, 정가 대비 {round((1-price*10000/lst)*100)}% 할인, 기본 {paid}건 + 무료 추가 {gift}건 = 총 {paid+gift}건')
    for x in l:
        if x[1] or x[4]: P(f'   - {x[0]} {x[1]}건' + (f' (+ 무료 {x[3]} {x[4]}건)' if x[4] else ''))
P('주석: 정가는 각 상품 1건 단가에 건수를 곱한 값. 수량별 추가 할인과 중복 적용 안 됨. 수량 조정 가능. 카페 무료 추가분은 A/S 제외. 500만원에만 언론 PR 포함.')
f=json.load(open('followers.json',encoding='utf-8'))['accounts']
r=json.load(open('references_data.json',encoding='utf-8'))
P('\n[직영 인스타 파워페이지 8개 — 이름 / 핸들 / 팔로워]')
tot=0;n=0
for g in r['insta']:
    if '직영' in g['label']:
        for x in g['rows']:
            h=x['k'].lstrip('@')
            if h in f:
                P(f"- {f[h]['name']} / @{h} / {f[h]['followers']:,}");tot+=f[h]['followers'];n+=1
P(f'합계 {tot:,} ({n}개)')
P('\n[진행 사례 건수(/^일베/ 제외)]')
for k,v in r.items():
    if isinstance(v,list): P(k, sum(len(g['rows']) for g in v))
open('tmp/data_summary.txt','w',encoding='utf-8').write(out.getvalue())
sys.stdout.reconfigure(encoding='utf-8');print(out.getvalue())

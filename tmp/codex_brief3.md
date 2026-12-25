너는 HTML 작성자다. 셸 명령·파일 읽기를 일절 하지 마라(필요한 것은 전부 아래에 있다). 아래 [1차본]을 고쳐 완성된 HTML 전체만 출력한다. <!DOCTYPE html> 로 시작해 </html> 로 끝. 코드펜스·설명·주석 메모 금지.
디자인 컨셉은 유지한다. 실제 영업 대표가 고객사 대표에게 쓰는 사람 말투. AI 말투·과장 대구법·면책투 금지.

[고칠 것]
1. products.html / references_data.json 을 런타임에 fetch·파싱·스크립트 주입하는 코드를 전부 삭제한다. 모든 수치를 HTML에 정적으로 쓴다. 공통 스크립트는 </body> 앞에 정적 <script defer src="./assets/track.js?v=3"></script> <script defer src="./assets/member.js"></script> <script defer src="./assets/cta.js"></script> 로 둔다(1차본이 쓰던 버전 쿼리가 있으면 그것을 유지). 예산 계산기 같은 순수 UI 스크립트는 유지.
2. 패키지 4구간 카드에 아래 정본의 판매가·정가·할인율·상품별 건수·무료 추가·총 건수를 전부 표기. "확인 ↗" 링크로 대신하지 않는다.
3. 인스타 섹션에 직영 8개 지면 표(이름·핸들·팔로워, 합계 221만)와 아래 인사이트 캡처 6장을 넣는다. 이미지는 자르지 않는다(object-fit: contain). 캡션은 아래 문구 그대로.
4. 진행 사례 건수를 정적 숫자로 보인다.
5. 환불 기준은 아래 상품별 문구로 교체하고 "~인 상품이 많습니다" 류는 삭제.
6. 1+1 설명을 아래 정본대로 바로잡는다. 1차본의 "계약 1건마다"는 카페 스탠다드에 적용되지 않으므로 틀렸다.
7. 실적 표기: "크몽 누적 거래 4,418건 · 평점 4.8점(리뷰 1,070건)".

[인사이트 캡처: ./assets/img/insights/ ]
insight-01.png : 조회 계정 35.4만 · 좋아요 268 · 공유 25 (광고 포함)
insight-02.png : 조회 13.2만 · 공유 4천 · 저장 679
insight-04.png : 조회 4.5만 · 저장 691 · 공유 244
insight-05.png : 조회 3.9만 · 공유 1.3천 · 저장 1.8천
insight-06.png : 조회 계정 3.6만 · 공유 220 · 저장 231 (광고 포함)
insight-07.png : 조회 3.4만 · 저장 1천 · 공유 721

[1+1 정본]
- 카페 바이럴: 디럭스(16,000원 · 원고 포함) 이상 등급만, 계약 건수만큼 삭제율 낮은 별도 카페에 1건씩 무료 추가. 스탠다드(13,000원)는 미적용. 추가분 A/S 제외.
- 핫딜: 전 등급 1:1 추가. 커뮤니티 핫딜·골드·로얄은 디럭스 카페 핫딜 1건, 디럭스·스탠다드는 스탠다드 카페 핫딜 1건 추가. 추가분 A/S 제외.
- "반값" 표현 금지.

[카페 바이럴 등급 정본, 1건]
스탠다드 13,000(원고 미포함·댓글1+대댓글1) / 디럭스 16,000(원고 포함·수정2) / 프리미엄 18,000(댓2+대댓2) / 로얄 35,000(댓5+대댓5). 최소 10건, 50건 10%·100건 15%·200건 이상 20% 할인.
고위험 업종: 스탠다드 30,000 / 디럭스 35,000 / 프리미엄 40,000.

[핫딜 카페 등급 예시]
로얄 89,000 맘이베베 / 골드 59,000 맘스홀릭베이비·꿀통 등 / 디럭스 49,000 레몬테라스·베베라운지·다이렉트결혼준비 등 / 스탠다드 39,000 파우더룸·여우야·맘스홀릭·강사모 등.

[환불 정본]
- 네이버 카페: 발행 없이 원고만 작성된 뒤 취소해도 원고비가 발생합니다. 진행이 시작된 뒤 환불은 잔여 건 기준 50% 한도입니다.
- 핫딜: 로얄·골드·디럭스가 2시간 안에 삭제되면 하위 등급으로 A/S합니다. 이 조건 때문에 결제 후 환불은 어렵습니다.
- 다음 카페: 원고 작성이 끝난 뒤에는 환불이 어렵습니다.
- 당근: 원고 작성 후 취소 시 건당 3,000원을 빼고 환불합니다. 진행 시작 후에는 잔여 건의 50%만 환불됩니다.
- 언론: 뉴스 송출 후에는 수정·삭제·환불이 불가합니다.

[패키지 정본 — VAT 별도. 판매가/정가/할인율/상품별 건수]
50만원: 정가 955,000원, 정가 대비 48% 할인, 기본 20건 + 무료 추가 15건 = 총 35건
   - 카페 바이럴 디럭스 5건 (+ 무료 카페 5건)
   - 카페 핫딜 디럭스 5건 (+ 무료 스탠다드 카페 핫딜 5건)
   - 블로그 배포 2단계 5건 (+ 무료 스레드 단순 배포 5건)
   - 스레드 배포 5건
150만원: 정가 3,385,000원, 정가 대비 56% 할인, 기본 75건 + 무료 추가 85건 = 총 160건
   - 카페 바이럴 디럭스 45건 (+ 무료 카페 60건)
   - 카페 핫딜 디럭스 10건 (+ 무료 스탠다드 카페 핫딜 10건)
   - 블로그 배포 2단계 10건 (+ 무료 스레드 단순 배포 10건)
   - 스레드 배포 10건 (+ 무료 스레드 단순 배포 5건)
200만원: 정가 4,670,000원, 정가 대비 57% 할인, 기본 90건 + 무료 추가 135건 = 총 225건
   - 카페 바이럴 디럭스 50건 (+ 무료 카페 85건)
   - 카페 핫딜 디럭스 10건 (+ 무료 스탠다드 카페 핫딜 10건)
   - 블로그 배포 2단계 10건 (+ 무료 스레드 단순 배포 10건)
   - 스레드 배포 20건 (+ 무료 스레드 단순 배포 30건)
500만원: 정가 12,405,000원, 정가 대비 60% 할인, 기본 215건 + 무료 추가 345건 = 총 560건
   - 카페 바이럴 디럭스 110건 (+ 무료 카페 200건)
   - 카페 핫딜 디럭스 30건 (+ 무료 스탠다드 카페 핫딜 30건)
   - 블로그 배포 2단계 35건 (+ 무료 스레드 단순 배포 35건)
   - 스레드 배포 35건 (+ 무료 스레드 단순 배포 75건)
   - 언론 PR(원고 작성 포함) 5건 (+ 무료 블로그 단순 배포 5건)
주석: 정가는 각 상품 1건 단가에 건수를 곱한 값. 수량별 추가 할인과 중복 적용 안 됨. 수량 조정 가능. 카페 무료 추가분은 A/S 제외. 500만원에만 언론 PR 포함.

[직영 인스타 파워페이지 8개 — 이름 / 핸들 / 팔로워]
- 일상의모든것 / @daily.all_ / 646,000
- 남녀생활백서 / @menwgirl / 394,000
- 여행여기서행복할것 / @travel_behappyhere / 332,000
- 이슈포인트 / @issue__point / 253,000
- 오늘밥뭐먹을래 / @5neul.bab / 189,000
- 일상기록 / @rest_behappyhere / 167,000
- 꽃분이 / @kkotbun_beauty / 137,000
- 먹을까 / @meogeulkka / 92,000
합계 2,210,000 (8개)

[진행 사례 건수(/^일베/ 제외)]
cafe 611
hotdeal 390
thread 63
insta 16
blog 41
danggeun 25

[1차본]
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#142f29">
<title>마케팅 상품 제안서 | (주)강한사람들 · 그느드컴퍼니</title>
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css');
:root{
  --ink:#162e28;
  --green:#155b46;
  --mint:#d6eddf;
  --lime:#dcf887;
  --paper:#f7f7f2;
  --white:#fff;
  --muted:#586a63;
  --line:#d9e0d9;
  --dark:#142f29;
  --radius:22px;
  --max:1160px;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:24px}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Pretendard Variable",Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;font-size:17px;line-height:1.7;letter-spacing:-.025em;word-break:keep-all;overflow-wrap:break-word;-webkit-font-smoothing:antialiased}
body,h1,h2,h3,h4,p,figure,dl,dd,ul,ol{margin:0}
a{color:inherit;text-decoration:none}
button,input,select{font:inherit;color:inherit}
button{cursor:pointer}
button:focus-visible,a:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #82bc54;outline-offset:5px}
img,svg{max-width:100%;display:block}
img{height:auto}
ul,ol{padding:0;list-style:none}
[hidden]{display:none!important}
::selection{background:var(--lime);color:var(--ink)}
.wrap{width:min(var(--max),calc(100% - 80px));margin-inline:auto}
.flex{display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap}
.grid{display:grid;gap:20px}
.grid>*{min-width:0}
.two{grid-template-columns:repeat(2,minmax(0,1fr))}
.three{grid-template-columns:repeat(3,minmax(0,1fr))}
.four{grid-template-columns:repeat(4,minmax(0,1fr))}
.eyebrow{font-size:12px;font-weight:750;letter-spacing:.13em;line-height:1.5;text-transform:uppercase}
.small{font-size:14px;color:var(--muted);line-height:1.65}
.number{font-variant-numeric:tabular-nums;letter-spacing:-.04em}
.link{display:inline-flex;align-items:center;gap:8px;font-weight:700;font-size:15px;color:var(--green);border-bottom:1px solid currentColor;padding-bottom:2px}
.link::after{content:"↗";font-size:16px}
.button{display:inline-flex;align-items:center;justify-content:center;gap:20px;min-height:56px;padding:14px 24px;background:var(--green);color:white;font-size:16px;font-weight:750;border-radius:12px;border:1px solid transparent;transition:background .2s,transform .2s}
.button:hover{transform:translateY(-2px);background:#0b4937}
.button.lime{background:var(--lime);color:var(--dark)}
.button.lime:hover{background:#ecffb1}
.button.outline{background:transparent;color:inherit;border-color:currentColor}
.button.outline:hover{background:#ffffff12}
.actions{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
.mast{background:var(--dark);color:white}
.masthead{padding:25px 0;border-bottom:1px solid #ffffff26}
.identity{display:flex;gap:12px;align-items:center;font-weight:800;font-size:17px;line-height:1.4}
.identity svg{width:36px;flex:none;color:var(--lime)}
.identity span{font-weight:500;color:#baccc3;font-size:14px;margin-left:8px}
.masthead nav{display:flex;gap:26px;align-items:center;color:#d7e4de;font-size:14px;font-weight:600}
.masthead nav a:hover{color:var(--lime)}
.hero{display:grid;grid-template-columns:1.25fr .85fr;gap:60px;align-items:center;padding:94px 0 100px}
.hero>*{min-width:0}
.hero .eyebrow{color:var(--lime);margin-bottom:28px}
h1,h2,h3,h4{line-height:1.28;letter-spacing:-.055em;text-wrap:balance}
h1{font-size:clamp(45px,5vw,73px);font-weight:800;max-width:680px}
h1 em{color:var(--lime);font-style:normal}
.hero-copy{font-size:20px;max-width:540px;color:#d3e1da;margin:27px 0 34px;line-height:1.8}
.hero .small{color:#bed0c7;margin-top:15px}
.hero-visual{position:relative;border:1px solid #ffffff27;border-radius:26px;background:#1c3c34;padding:28px;isolation:isolate;overflow:hidden}
.hero-visual::before{content:"";position:absolute;inset:0;z-index:-1;background-image:radial-gradient(#c4e6d226 1px,transparent 1px);background-size:18px 18px}
.hero-visual .eyebrow{color:#b9cec3;margin:0}
.map-center{margin:32px auto 22px;display:grid;place-items:center;border-radius:50%;width:148px;aspect-ratio:1;background:var(--lime);color:var(--dark);font-weight:800;font-size:23px;box-shadow:0 0 0 12px #dffb8810,0 0 0 25px #dffb8808}
.map-center span{display:block;font-size:12px;letter-spacing:.12em;text-align:center;margin-bottom:3px}
.map-lines{width:100%;height:56px;color:#94baa6}
.map-items{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;text-align:center}
.map-items a{padding:17px 5px;background:#284b40;border:1px solid #ffffff21;border-radius:12px;font-size:16px;font-weight:750;transition:background .2s}
.map-items a:hover{background:#376052}
.map-items small{display:block;font-size:12px;font-weight:500;color:#bdd3c7;margin-top:4px}
.map-caption{color:#c6d8ce;font-size:14px;line-height:1.6;margin-top:24px;text-align:center}
.proof{background:white;border-bottom:1px solid var(--line)}
.proof-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));padding:39px 0}
.proof-grid>div{padding:0 26px;border-left:1px solid var(--line);min-width:0}
.proof-grid>div:first-child{padding-left:0;border:0}
.proof-grid dt{font-size:14px;color:var(--muted);font-weight:600}
.proof-grid dd{font-size:clamp(28px,3vw,43px);line-height:1.3;font-weight:800;margin:7px 0;letter-spacing:-.05em}
.proof-grid dd small{font-size:17px;margin-left:4px}
.proof-grid .small{font-size:13px}
.proof-grid .metric-detail{font-size:15px;font-weight:650;letter-spacing:-.03em}
.section{padding:104px 0}
.section+.section{border-top:1px solid var(--line)}
.white{background:white}
.section-head{display:grid;grid-template-columns:1.2fr .8fr;gap:36px;align-items:end;margin-bottom:44px}
.section-head>*{min-width:0}
.section-head .eyebrow,.label{color:var(--green);margin-bottom:14px}
h2{font-size:clamp(34px,4vw,50px);font-weight:800}
.section-head p{font-size:18px;color:var(--muted);line-height:1.8}
h3{font-size:26px;font-weight:780}
h4{font-size:19px;font-weight:750}
.choice{display:block;position:relative;padding:30px 28px;background:white;border:1px solid var(--line);border-radius:var(--radius);transition:border-color .2s,transform .2s;min-height:225px}
.choice:hover{border-color:var(--green);transform:translateY(-4px)}
.choice .index{display:block;font-size:13px;color:var(--green);font-weight:750;margin-bottom:34px}
.choice h3{font-size:23px;margin-bottom:12px}
.choice p{font-size:15px;color:var(--muted)}
.choice .arrow{position:absolute;top:24px;right:26px;width:34px;height:34px;display:grid;place-items:center;border:1px solid var(--line);border-radius:50%;font-size:20px}
.case-links{margin-top:28px;padding:24px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);display:flex;gap:16px 28px;flex-wrap:wrap;align-items:center;font-size:15px}
.case-links strong{margin-right:auto}
.case-links a:hover{text-decoration:underline;text-underline-offset:5px}
.case-links a::after{content:" ↗";color:var(--green)}
.panel{border:1px solid var(--line);border-radius:var(--radius);background:white;padding:34px}
.tint{background:#edf4ed;border-color:#d6e6da}
.panel p{color:var(--muted);margin-top:12px}
.panel h3+.small{margin-top:10px}
.price{font-size:clamp(29px,3vw,40px);font-weight:800;line-height:1.3;letter-spacing:-.05em;font-variant-numeric:tabular-nums}
.price small{font-size:16px;font-weight:600;letter-spacing:-.025em}
.price-row{display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px 16px;padding:19px 0;border-bottom:1px solid var(--line)}
.price-row:first-child{padding-top:0}
.price-row:last-child{border-bottom:0;padding-bottom:0}
.price-row dt{font-weight:650;font-size:16px}
.price-row dd{font-weight:800;font-size:22px;line-height:1.4;letter-spacing:-.035em;font-variant-numeric:tabular-nums}
.price-row dd small{font-size:14px;color:var(--muted);font-weight:550}
.price-row .sub{display:block;font-size:13px;color:var(--muted);font-weight:500;margin-top:4px}
.badge{display:inline-flex;align-items:center;padding:5px 10px;border-radius:6px;background:var(--mint);color:var(--green);font-size:13px;font-weight:750;letter-spacing:-.02em}
.cafe-main{grid-template-columns:1fr 1.2fr;gap:24px}
.cafe-main .panel{display:flex;flex-direction:column;align-items:flex-start}
.cafe-main .price{margin:26px 0 6px}
.cafe-main .actions{margin-top:auto;padding-top:28px;gap:24px}
.pills{display:flex;flex-wrap:wrap;gap:8px;margin-top:24px}
.pills span{padding:9px 14px;background:var(--paper);border:1px solid var(--line);border-radius:9px;font-weight:750;font-size:19px}
.extension{margin-top:50px}
.subhead{margin-bottom:22px}
.subhead h3{font-size:28px}
.extension article{border-top:2px solid var(--green);padding:22px 5px 0}
.extension .eyebrow{color:var(--green);margin-bottom:16px}
.extension p{margin-top:12px;font-size:16px;color:var(--muted)}
.plus{margin-top:44px;background:var(--dark);color:white;border-radius:var(--radius);display:grid;grid-template-columns:auto 1fr;gap:34px;align-items:center;padding:36px}
.plus .big{font-size:65px;font-weight:850;line-height:1;color:var(--lime);letter-spacing:-.08em}
.plus h3{font-size:23px}
.plus p{color:#c7dad0;font-size:16px;margin-top:10px}
.plus .small{font-size:14px;color:#b4ccc0}
.hotdeal{grid-template-columns:1.12fr .88fr;align-items:start;gap:24px}
.hotdeal .panel h3{margin-bottom:25px}
.hotdeal .small{margin-top:20px}
.note{padding:22px;background:#eff5eb;border-radius:14px;font-size:15px;color:var(--green);line-height:1.7}
.note strong{display:block;font-size:18px;margin-bottom:5px}
.calc{background:#e1eddf;border-color:#d4e3d1}
.calc label{display:block;font-size:14px;font-weight:700;margin:18px 0 8px}
.calc select,.calc input{width:100%;min-width:0;padding:13px 14px;border:1px solid #becfbe;background:white;border-radius:9px;min-height:52px;font-size:16px}
.counter{display:grid;grid-template-columns:50px 1fr 50px;gap:8px}
.counter input{text-align:center;appearance:textfield;-moz-appearance:textfield}
.counter input::-webkit-inner-spin-button,.counter input::-webkit-outer-spin-button{-webkit-appearance:none;margin:0}
.counter button{border:1px solid #becfbe;border-radius:9px;background:white;font-size:24px}
.counter button:hover{background:#f5fcf0}
.total{margin-top:24px;padding-top:22px;border-top:1px solid #b9cdbb}
.total span{font-size:14px;font-weight:650;display:block}
.total output{display:block;font-size:clamp(29px,3.3vw,42px);font-weight:850;letter-spacing:-.055em;line-height:1.35;margin:6px 0}
.calc .small{font-size:13px;margin-top:9px}
.service-list{border-top:2px solid var(--ink)}
.service{display:grid;grid-template-columns:.82fr 1.25fr .88fr;gap:32px;align-items:start;padding:36px 0;border-bottom:1px solid var(--line)}
.service>*{min-width:0}
.service h3{font-size:25px}
.service .eyebrow{color:var(--green);margin-bottom:10px}
.service p{color:var(--muted);font-size:16px}
.service .link{margin-top:15px;margin-right:17px}
.service .price{font-size:26px}
.service .terms{text-align:right}
.service .terms .small{display:block;margin-top:7px;font-size:14px}
.service .terms strong{font-size:19px}
.instagram{background:#173a31;color:white}
.instagram .section-head .eyebrow{color:var(--lime)}
.instagram .section-head p,.instagram .small{color:#c6d9cf}
.ig-summary{display:grid;grid-template-columns:1fr 1fr;gap:22px}
.ig-stat{border:1px solid #ffffff30;border-radius:var(--radius);padding:32px;background:#20463b}
.ig-stat .eyebrow{color:#bed6c9}
.ig-stat strong{display:block;color:var(--lime);font-size:clamp(46px,6vw,80px);font-weight:800;line-height:1.25;letter-spacing:-.065em;margin-top:12px}
.ig-stat p{font-size:15px;color:#cee2d6;margin-top:10px}
.ig-pack{padding:30px 0 0;margin-top:32px;border-top:1px solid #ffffff33}
.ig-pack h3{font-size:23px}
.discounts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:20px}
.discounts div{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;padding:20px;background:#285044;border-radius:14px}
.discounts span{font-size:16px;font-weight:600}
.discounts strong{font-size:28px;color:var(--lime);letter-spacing:-.04em}
.ig-list{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:26px}
.ig-list li{border:1px solid #ffffff30;border-radius:12px;padding:17px;font-size:16px;font-weight:700;overflow-wrap:anywhere}
.ig-list small{display:block;color:#b7d2c2;font-weight:500;margin-top:4px}
.ig-gallery{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin:30px 0}
.ig-gallery figure{background:white;border-radius:18px;overflow:hidden;color:var(--ink)}
.ig-gallery img{width:100%;height:auto}
.ig-gallery figcaption{font-size:14px;padding:14px 18px;font-weight:600}
.ig-bottom{margin-top:35px}
.ig-bottom .link{color:var(--lime)}
.package{display:flex;flex-direction:column;background:white;border:1px solid var(--line);border-radius:18px;padding:26px 23px;min-width:0}
.package .eyebrow{color:var(--green)}
.package h3{font-size:clamp(29px,3vw,39px);margin:17px 0 24px;letter-spacing:-.055em}
.package h3 small{font-size:17px}
.package-info{padding-top:18px;border-top:1px solid var(--line);font-size:15px;color:var(--muted);line-height:1.75;flex:1}
.package-info div+div{margin-top:6px}
.package-info b{color:var(--ink)}
.package-info .saving{font-size:20px;color:var(--green);font-weight:800}
.package .link{margin-top:24px;align-self:flex-start;font-size:14px}
.package-foot{margin-top:26px}
.process{counter-reset:step;margin-top:42px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:22px}
.process li{counter-increment:step;border-top:1px solid var(--line);padding-top:21px}
.process li::before{display:block;content:"0" counter(step);font-size:13px;font-weight:800;color:var(--green);margin-bottom:14px}
.process h4{margin-bottom:8px}
.process p{font-size:15px;color:var(--muted)}
.payment{margin-bottom:48px}
.payment article{background:#eef4ee;padding:24px;border-radius:16px}
.payment article strong{display:block;font-size:22px;color:var(--green);margin-top:12px;line-height:1.4}
.payment article p{font-size:15px;font-weight:650}
.terms-table{border-top:2px solid var(--ink)}
.terms-table>div{display:grid;grid-template-columns:28% 1fr;gap:25px;padding:22px 0;border-bottom:1px solid var(--line)}
.terms-table dt{font-weight:750}
.terms-table dd{color:var(--muted);font-size:16px}
.terms-table dd p+p{margin-top:9px}
.refund{margin-top:32px;border:1px solid var(--line);border-radius:15px;padding:25px}
.refund h3{font-size:21px;margin-bottom:12px}
.refund p{font-size:16px;color:var(--muted)}
.refund .link{margin-top:15px}
.close{padding:92px 0;background:var(--lime);color:var(--dark)}
.close .eyebrow{margin-bottom:18px}
.close h2{max-width:730px}
.close p{font-size:18px;margin:20px 0 28px;max-width:720px}
.close .small{font-size:15px;margin-top:16px;margin-bottom:0;color:#39503a}
.close .button{background:var(--dark)}
.close .button:hover{background:var(--green)}
.close .button.outline{color:var(--dark);background:transparent}
.close .button.outline:hover{background:#ffffff55}
.contacts{background:white;padding:85px 0 50px}
.contact-card{border:1px solid var(--line);border-radius:20px;overflow:hidden;background:var(--paper)}
.contact-card img{width:100%;aspect-ratio:4/5;object-fit:cover}
.contact-body{padding:26px;background:white}
.contact-body h3{font-size:23px}
.contact-body p{color:var(--muted);margin:7px 0;font-size:15px}
.contact-body a.email{display:block;overflow-wrap:anywhere;font-size:16px;font-weight:600;color:var(--green);margin-bottom:18px}
.contact-body .button{width:100%}
.contact-line{border-top:1px solid var(--line);padding-top:29px;margin-top:36px}
.contact-line address{font-style:normal;color:var(--muted);font-size:15px}
.contact-line .phone{font-size:24px;font-weight:800;letter-spacing:-.035em}
.footer{padding:26px 0 calc(100px + env(safe-area-inset-bottom));background:white;color:var(--muted);font-size:13px}
.footer .wrap{border-top:1px solid var(--line);padding-top:25px}
.footer a{font-weight:650}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
@media(max-width:960px){
  .wrap{width:calc(100% - 56px)}
  .hero{grid-template-columns:1fr .85fr;gap:28px;padding:74px 0}
  .hero-visual{padding:20px}
  .map-items a{font-size:14px}
  .masthead nav{gap:15px}
  .proof-grid>div{padding:0 16px}
  .section{padding:80px 0}
  .four{grid-template-columns:repeat(2,minmax(0,1fr))}
  .choice{padding:24px 20px}
  .panel{padding:25px}
  .service{gap:20px}
  .ig-list{grid-template-columns:repeat(2,minmax(0,1fr))}
  .process{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media(max-width:740px){
  body{font-size:16px}
  .wrap{width:calc(100% - 40px)}
  .masthead{padding:20px 0}
  .masthead nav{display:none}
  .identity{font-size:16px;gap:9px}
  .identity span{font-size:13px;margin-left:4px}
  .identity svg{width:30px}
  .hero{grid-template-columns:1fr;gap:38px;padding:57px 0 45px}
  .hero .eyebrow{margin-bottom:20px}
  h1{font-size:clamp(37px,10.3vw,55px)}
  .hero-copy{font-size:17px;margin:22px 0 26px}
  .hero-visual{padding:23px}
  .hero-visual .eyebrow{margin:0}
  .map-center{width:115px;margin:25px auto 10px;font-size:20px}
  .map-lines{height:42px}
  .map-items a{font-size:15px;padding:14px 3px}
  .map-items small{font-size:11px}
  .map-caption{font-size:13px;margin-top:17px}
  .proof-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:0;padding:12px 0}
  .proof-grid>div,.proof-grid>div:first-child{padding:20px 12px;border:0}
  .proof-grid>div:nth-child(odd){padding-left:0;border-right:1px solid var(--line)}
  .proof-grid>div:nth-child(even){padding-right:0;padding-left:18px}
  .proof-grid>div:nth-child(n+3){border-top:1px solid var(--line)}
  .proof-grid dt{font-size:13px}
  .proof-grid dd{font-size:30px}
  .proof-grid .small{font-size:12px}
  .proof-grid .metric-detail{font-size:14px}
  .section{padding:65px 0}
  .section-head{grid-template-columns:1fr;gap:17px;margin-bottom:30px}
  .section-head p{font-size:16px}
  h2{font-size:34px}
  h3{font-size:23px}
  .two,.three,.cafe-main,.hotdeal,.ig-summary{grid-template-columns:1fr}
  .grid{gap:14px}
  .choice{min-height:auto;padding:23px}
  .choice .index{margin-bottom:18px}
  .choice h3{font-size:21px}
  .case-links{gap:13px 19px;font-size:14px}
  .case-links strong{width:100%}
  .panel{padding:23px 20px;border-radius:17px}
  .cafe-main .price{margin-top:20px}
  .pills{gap:6px}
  .pills span{font-size:16px;padding:8px 10px}
  .extension{margin-top:37px}
  .extension .grid{gap:25px}
  .extension article{padding-top:17px}
  .extension .eyebrow{margin-bottom:10px}
  .subhead h3{font-size:24px}
  .plus{grid-template-columns:1fr;padding:25px 22px;gap:18px;margin-top:32px}
  .plus .big{font-size:52px}
  .plus h3{font-size:21px}
  .plus p{font-size:15px}
  .price-row dt{font-size:15px}
  .price-row dd{font-size:20px}
  .service{grid-template-columns:1fr;gap:14px;padding:28px 0}
  .service .terms{text-align:left}
  .service .terms .small{margin-top:5px}
  .service .price{font-size:24px}
  .service .link{margin-top:12px}
  .ig-summary{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
  .ig-stat{padding:19px 14px;border-radius:15px}
  .ig-stat .eyebrow{font-size:11px;letter-spacing:.02em}
  .ig-stat strong{font-size:38px}
  .ig-stat p{font-size:13px}
  .discounts{gap:7px}
  .discounts div{padding:14px 10px;display:block;text-align:center}
  .discounts span{font-size:14px;display:block}
  .discounts strong{font-size:24px}
  .ig-list{gap:8px}
  .ig-list li{padding:13px;font-size:14px}
  .ig-gallery{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
  .ig-gallery figcaption{font-size:12px;padding:10px}
  .package{padding:20px 15px}
  .package .eyebrow{font-size:11px;letter-spacing:.06em}
  .package h3{font-size:27px;margin:13px 0 18px}
  .package h3 small{font-size:14px}
  .package-info{font-size:14px}
  .package .link{font-size:13px}
  .process{gap:22px 16px;margin-top:32px}
  .process h4{font-size:17px}
  .process p{font-size:14px}
  .payment{margin-bottom:37px}
  .payment article{padding:21px}
  .payment article strong{font-size:20px;margin-top:6px}
  .terms-table>div{grid-template-columns:1fr;gap:8px;padding:19px 0}
  .terms-table dd{font-size:15px}
  .refund{padding:21px}
  .close{padding:65px 0}
  .close p{font-size:16px}
  .close .small{font-size:14px}
  .close .actions,.hero .actions{display:grid;grid-template-columns:1fr}
  .button{min-height:53px;font-size:15px;padding:13px 19px}
  .contacts{padding:62px 0 34px}
  .contact-body{padding:21px}
  .contact-line{gap:12px}
  .footer{padding-bottom:calc(115px + env(safe-area-inset-bottom))}
}
@media(max-width:350px){
  .wrap{width:calc(100% - 32px)}
  .four{grid-template-columns:1fr}
  .ig-summary{grid-template-columns:1fr}
  .identity span{display:block;margin-left:0}
  .discounts span{font-size:12px}
  .discounts strong{font-size:21px}
}
@media(prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  *,*::before,*::after{transition:none!important;animation:none!important}
}
@media print{
  @page{size:A4;margin:14mm}
  body{background:white;font-size:11pt;-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .wrap{width:100%}
  .section,.contacts,.close{padding:28px 0}
  .masthead nav,.calc,.footer,.hero-visual{display:none}
  .hero{display:block;padding:35px 0}
  h1{font-size:37pt}
  h2{font-size:25pt}
  .section-head{margin-bottom:22px}
  .panel,.package,.choice,.service,.plus,.terms-table>div,.contact-card,.ig-stat,.payment article{break-inside:avoid}
  .hotdeal{grid-template-columns:1fr}
  .contact-card img{max-height:320px;object-fit:contain}
  .button{border:1px solid currentColor}
}
</style>
</head>
<body>
<!--
저장소 텍스트 읽기 명령의 승인 요청이 거부되어 products.html과 JSON의 실제 구조, 공통 스크립트 동작 및 버전, 인스타 캡처를 사전 검증하지 못했습니다.
아래 코드는 동일 출처에서 정본을 읽어 확인 가능한 값만 보완합니다. 정본 구조에 따른 추출 결과와 390px·1440px 렌더링은 실측하지 못했습니다.
명함 두 장은 원본 이미지를 확인했습니다.
-->
<header class="mast" id="top">
  <div class="wrap">
    <div class="masthead flex">
      <a href="./index.html?client=1" class="identity" aria-label="강한사람들과 그느드컴퍼니 소개">
        <svg viewBox="0 0 40 40" fill="none" aria-hidden="true">
          <path d="M4 20 20 4l16 16-16 16L4 20Z" stroke="currentColor" stroke-width="3"/>
          <path d="m13 21 5 5L29 15" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <div>(주)강한사람들 <span>그느드컴퍼니</span></div>
      </a>
      <nav aria-label="제안서 목차">
        <a href="#guide">상품 선택</a>
        <a href="#cafe">상품·단가</a>
        <a href="#instagram">인스타그램</a>
        <a href="#packages">패키지</a>
        <a href="#terms">정산·A/S</a>
        <a href="#contact">담당자</a>
      </nav>
    </div>
    <div class="hero">
      <div>
        <div class="eyebrow">Marketing proposal &nbsp; / &nbsp; 전체 상품 안내</div>
        <h1>광고를 보고 검색해도 <em>후기가 없으면</em> 구매를 망설입니다.</h1>
        <p class="hero-copy">대표님 상품을 처음 본 분이 어떤 점을 궁금해할지부터 살펴보겠습니다. 검색할 때 읽을 후기와 구매를 결정할 만한 행사 소식을 나눠서 제안드립니다.</p>
        <div class="actions">
          <a class="button lime" href="https://tally.so/r/GezMLZ?source=outbound" target="_blank" rel="noopener">우리 상품 원고 무료로 받아보기 <span aria-hidden="true">↗</span></a>
          <a class="button outline" href="#guide">상품 살펴보기 <span aria-hidden="true">↓</span></a>
        </div>
        <p class="small">신청 후 24시간 내 맞춤 원고·기획 샘플 1건 무료 · 계약 의무 없음</p>
      </div>
      <div class="hero-visual">
        <div class="flex">
          <span class="eyebrow">Customer journey</span>
          <span class="eyebrow">01 — 03</span>
        </div>
        <div class="map-center"><div><span>BRAND</span>우리 상품</div></div>
        <svg class="map-lines" viewBox="0 0 360 56" preserveAspectRatio="none" fill="none" aria-hidden="true">
          <path d="M180 0V16Q180 24 172 24H68Q60 24 60 32V51M180 0V51M180 16Q180 24 188 24H292Q300 24 300 32V51" stroke="currentColor" stroke-width="1.5"/>
          <g fill="currentColor"><circle cx="60" cy="51" r="3"/><circle cx="180" cy="51" r="3"/><circle cx="300" cy="51" r="3"/></g>
        </svg>
        <div class="map-items">
          <a href="#instagram">처음 발견<small>인스타·스레드</small></a>
          <a href="#cafe">검색·비교<small>카페·블로그</small></a>
          <a href="#hotdeal">구매 결정<small>핫딜·행사</small></a>
        </div>
        <p class="map-caption">지금 가장 필요한 단계부터 선택하실 수 있습니다.</p>
      </div>
    </div>
  </div>
</header>

<main>
  <section class="proof" aria-label="실적 및 채널 규모">
    <div class="wrap">
      <dl class="proof-grid">
        <div>
          <dt>크몽 고객 평점</dt>
          <dd class="number">4.8<small>점</small></dd>
          <div class="small" id="kmong-record"><a href="./products.html?client=1">거래·누적 실적 보기 ↗</a></div>
        </div>
        <div>
          <dt>진행 사례</dt>
          <dd class="number" id="reference-count"><a class="metric-detail" href="./references.html?tab=cafe&amp;client=1">사례 모아보기 ↗</a></dd>
          <div class="small">채널별 실제 진행 자료</div>
        </div>
        <div>
          <dt>네이버 카페</dt>
          <dd class="number">3,000+</dd>
          <div class="small">제휴·진행 네트워크</div>
        </div>
        <div>
          <dt>인스타 전체 팔로워</dt>
          <dd class="number">221만<small>명</small></dd>
          <div class="small">파워페이지 직영 8개</div>
        </div>
      </dl>
    </div>
  </section>

  <section class="section" id="guide">
    <div class="wrap">
      <div class="section-head">
        <div>
          <div class="eyebrow">01 &nbsp; / &nbsp; Where to start</div>
          <h2>이번에 꼭 필요한 일이 무엇인가요?</h2>
        </div>
        <p>신제품을 처음 알릴 때와 이미 잘 팔리는 상품의 행사를 준비할 때, 먼저 써야 할 예산이 다릅니다. 아래에서 가까운 상황을 골라 보세요.</p>
      </div>
      <div class="grid three">
        <a class="choice" href="#cafe">
          <span class="index">01 &nbsp; 검색 결과</span><span class="arrow" aria-hidden="true">↓</span>
          <h3>제품명으로 검색해도 읽을 만한 글이 적어요.</h3>
          <p>카페 후기와 블로그에서 고객이 자주 묻는 질문을 하나씩 다룹니다.</p>
        </a>
        <a class="choice" href="#hotdeal">
          <span class="index">02 &nbsp; 할인 행사</span><span class="arrow" aria-hidden="true">↓</span>
          <h3>행사 기간에 구매 고객을 모으고 싶어요.</h3>
          <p>할인가와 쿠폰, 배송 조건을 정리해 카페·커뮤니티 핫딜에 소개합니다.</p>
        </a>
        <a class="choice" href="#instagram">
          <span class="index">03 &nbsp; 브랜드 소개</span><span class="arrow" aria-hidden="true">↓</span>
          <h3>아직 우리 상품을 모르는 분께 알리고 싶어요.</h3>
          <p>인스타 파워페이지와 스레드에 맞춰 사진과 첫 문장을 기획합니다.</p>
        </a>
      </div>
      <div class="case-links">
        <strong>먼저 진행 사례를 보셔도 좋습니다.</strong>
        <a href="./references.html?tab=cafe&amp;client=1">카페</a>
        <a href="./references.html?tab=hotdeal&amp;client=1">핫딜</a>
        <a href="./references.html?tab=thread&amp;client=1">스레드</a>
        <a href="./references.html?tab=blog&amp;client=1">블로그</a>
        <a href="./references.html?tab=press&amp;client=1">언론 PR</a>
      </div>
    </div>
  </section>

  <section class="section white" id="cafe">
    <div class="wrap">
      <div class="section-head">
        <div>
          <div class="eyebrow">02 &nbsp; / &nbsp; Naver cafe</div>
          <h2>고객이 검색할 질문부터 원고에 담겠습니다.</h2>
        </div>
        <p>예를 들어 생활용품이라면 크기와 보관 방법, 사용 후 세척까지 궁금해합니다. 제품 자료와 실제 사용 경험을 토대로 카페에 맞는 주제를 정합니다.</p>
      </div>
      <div class="flex subhead">
        <h3>네이버 카페 후기·시딩</h3>
        <span class="small">1건 기준 · 모든 금액 VAT 별도</span>
      </div>
      <div class="grid cafe-main">
        <article class="panel tint">
          <span class="badge">일반 업종</span>
          <div class="price">13,000원~ <small>/ 건</small></div>
          <p>상품을 구매할 만한 분들이 모인 카페를 찾고, 해당 카페에서 관심을 가질 만한 내용으로 원고를 준비합니다.</p>
          <p><strong>원고 수정 2회 무료</strong></p>
          <div class="actions">
            <a class="link" href="./cafe.html?client=1">카페 상품 상세</a>
            <a class="link" href="./references.html?tab=cafe&amp;client=1">진행 사례</a>
          </div>
        </article>
        <article class="panel">
          <span class="badge">고위험 업종 별도 단가</span>
          <h3 style="margin-top:20px">병의원·금융·보험·법률·창업 등</h3>
          <p>업종과 게시할 내용, 희망 카페를 먼저 알려주시면 적용 단가를 확인해 드립니다.</p>
          <div class="pills" aria-label="고위험 업종 건당 단가">
            <span>30,000원</span><span>35,000원</span><span>40,000원</span>
          </div>
          <p class="small">일반 업종과 별도로 적용하는 건당 금액입니다.</p>
        </article>
      </div>

      <div class="extension">
        <div class="flex subhead">
          <h3>카페 글을 확장하는 세 가지 방법</h3>
          <a class="link" href="./cafe.html?client=1">구성 자세히 보기</a>
        </div>
        <div class="grid three">
          <article>
            <div class="eyebrow">A &nbsp; / &nbsp; 2 steps</div>
            <h4>2단계 전환형</h4>
            <p>먼저 고객이 겪는 불편을 짚고, 이어서 상품을 선택할 때 확인할 내용과 구매 방법을 소개합니다.</p>
            <div class="small" data-product="2단계 전환형"></div>
          </article>
          <article>
            <div class="eyebrow">B &nbsp; / &nbsp; Social</div>
            <h4>SNS 확산형</h4>
            <p>카페에서 설명한 내용을 사진과 짧은 문장으로 다시 구성해 SNS에서도 소개합니다.</p>
            <div class="small" data-product="SNS 확산형"></div>
          </article>
          <article>
            <div class="eyebrow">C &nbsp; / &nbsp; Guide</div>
            <h4>정보공유형</h4>
            <p>구매 전 비교할 항목이나 사용 방법을 정리해, 비슷한 고민을 가진 분들이 참고할 수 있게 만듭니다.</p>
            <div class="small" data-product="정보공유형"></div>
          </article>
        </div>
      </div>

      <aside class="plus">
        <div class="big">1+1</div>
        <div>
          <h3>계약하신 건수만큼 카페 게시글을 추가해 드립니다.</h3>
          <p>계약 1건마다 하위 등급의 삭제율이 낮은 별도 카페에 1건을 무료로 추가합니다. 예를 들어 10건을 계약하시면 계약분 10건에 무료 10건이 더해집니다.</p>
          <p class="small">계약분은 약정 단가로 진행하며, 무료 추가분은 A/S에서 제외됩니다.</p>
        </div>
      </aside>
    </div>
  </section>

  <section class="section" id="hotdeal">
    <div class="wrap">
      <div class="section-head">
        <div>
          <div class="eyebrow">03 &nbsp; / &nbsp; Hot deal</div>
          <h2>행사가 있다면 실제 결제액부터 보여주세요.</h2>
        </div>
        <p>쿠폰을 적용하면 얼마인지, 배송비는 얼마인지, 어떤 구성이 유리한지 정리해 드립니다. 네이버 쇼핑 최저가가 필수 조건은 아닙니다.</p>
      </div>
      <div class="grid hotdeal">
        <article class="panel">
          <div class="flex">
            <h3>카페·커뮤니티 핫딜</h3>
            <span class="small" style="margin-top:0;margin-bottom:25px">1건 · VAT 별도</span>
          </div>
          <dl>
            <div class="price-row"><dt>스탠다드</dt><dd>39,000원</dd></div>
            <div class="price-row"><dt>디럭스</dt><dd>49,000원</dd></div>
            <div class="price-row"><dt>골드</dt><dd>59,000원</dd></div>
            <div class="price-row"><dt>로얄 <span class="sub">맘이베베</span></dt><dd>89,000원</dd></div>
            <div class="price-row"><dt>커뮤니티 핫딜</dt><dd>50,000원~</dd></div>
          </dl>
          <p class="small" id="grade-rule">카페 핫딜은 게시할 카페의 등급에 따라 건당 금액이 달라집니다.</p>
          <div class="note" style="margin-top:22px">
            <strong>행사 전에 보내주실 내용</strong>
            상품 링크, 평소 판매가, 행사 기간, 쿠폰과 배송 조건을 보내주시면 알맞은 게시판을 함께 정하겠습니다.
          </div>
          <div class="actions" style="margin-top:24px">
            <a class="link" href="./references.html?tab=hotdeal&amp;client=1">핫딜 진행 사례</a>
            <a class="link" href="#terms">삭제 시 A/S 기준</a>
          </div>
        </article>
        <form class="panel calc" id="calculator">
          <div class="eyebrow label">Budget calculator</div>
          <h3>행사 예산 미리 계산하기</h3>
          <label for="deal-type">진행 지면</label>
          <select id="deal-type">
            <option value="39000">카페 · 스탠다드</option>
            <option value="49000">카페 · 디럭스</option>
            <option value="59000">카페 · 골드</option>
            <option value="89000">카페 · 로얄(맘이베베)</option>
            <option value="50000">커뮤니티 핫딜 · 시작 단가</option>
          </select>
          <label for="quantity">진행 건수</label>
          <div class="counter">
            <button type="button" id="minus" aria-label="한 건 줄이기">−</button>
            <input type="number" id="quantity" min="1" max="9999" step="1" value="5" inputmode="numeric" aria-label="핫딜 진행 건수">
            <button type="button" id="plus" aria-label="한 건 늘리기">+</button>
          </div>
          <div class="total" aria-live="polite">
            <span id="formula">39,000원 × 5건</span>
            <output for="deal-type quantity" id="estimate">195,000원</output>
            <p class="small" id="estimate-note">VAT 별도 · 선택한 카페 등급의 게시 비용입니다.</p>
          </div>
          <p class="small">장수왕 구매비는 별도입니다.</p>
        </form>
      </div>
    </div>
  </section>

  <section class="section white" id="media">
    <div class="wrap">
      <div class="section-head">
        <div>
          <div class="eyebrow">04 &nbsp; / &nbsp; Search &amp; media</div>
          <h2>검색에 남길 글과 널리 알릴 소식을 구분합니다.</h2>
        </div>
        <p>사용법을 길게 설명할 때는 블로그가 편합니다. 신제품 출시나 사업 소식을 기사로 남겨야 한다면 언론 PR을 먼저 검토하겠습니다.</p>
      </div>
      <div class="service-list">
        <article class="service" id="thread">
          <div>
            <div class="eyebrow">01 &nbsp; / &nbsp; Threads</div>
            <h3>스레드</h3>
          </div>
          <div>
            <p>파워스레드 등 상품에 맞춰 짧은 글과 대화의 주제를 준비합니다. 제품의 특징 가운데 사람들이 경험을 나누기 좋은 소재를 골라 소개합니다.</p>
            <a class="link" href="./references.html?tab=thread&amp;client=1">스레드 사례</a>
          </div>
          <div class="terms">
            <strong>파워스레드 등</strong>
            <div class="small" data-product="파워스레드"></div>
            <a class="link" href="./products.html?client=1">상품별 단가</a>
          </div>
        </article>
        <article class="service" id="blog">
          <div>
            <div class="eyebrow">02 &nbsp; / &nbsp; Blog</div>
            <h3>블로그 배포</h3>
          </div>
          <div>
            <p>준비해 두신 원고를 블로그에 배포합니다. 제품 비교, 사용 방법, 자주 받는 질문을 자세히 설명하기에 좋습니다.</p>
            <a class="link" href="./references.html?tab=blog&amp;client=1">블로그 사례</a>
          </div>
          <div class="terms">
            <div class="price">15,000원 <small>/ 건</small></div>
            <span class="small">원고 미포함 · VAT 별도</span>
          </div>
        </article>
        <article class="service" id="press">
          <div>
            <div class="eyebrow">03 &nbsp; / &nbsp; Press</div>
            <h3>언론 PR</h3>
          </div>
          <div>
            <p>신제품 출시, 수상, 제휴처럼 기사화할 소식과 근거 자료를 검토합니다. 실제 기사화 성과가 필요한 경우에 권해 드립니다.</p>
            <a class="link" href="./press.html?client=1">언론 PR 상세</a>
            <a class="link" href="./references.html?tab=press&amp;client=1">송출 사례</a>
          </div>
          <div class="terms">
            <strong>송출 확인 후 정산</strong>
            <span class="small">매체와 기사 내용에 따라 견적 안내</span>
          </div>
        </article>
        <article class="service" id="search">
          <div>
            <div class="eyebrow">04 &nbsp; / &nbsp; Search</div>
            <h3>카페·블로그 상위노출</h3>
          </div>
          <div>
            <p>고객이 실제로 검색할 단어와 원하는 노출 지면을 알려주세요. 해당 검색 결과를 확인하고 진행 가능 여부와 금액을 안내하겠습니다.</p>
            <a class="link" href="./products.html?client=1">세부 상품 보기</a>
          </div>
          <div class="terms">
            <strong>노출 확인 후 정산</strong>
            <span class="small">카페·블로그 상위노출 공통</span>
          </div>
        </article>
      </div>
    </div>
  </section>

  <section class="section instagram" id="instagram">
    <div class="wrap">
      <div class="section-head">
        <div>
          <div class="eyebrow">05 &nbsp; / &nbsp; Instagram by 그느드컴퍼니</div>
          <h2>상품을 처음 보는 분도 한눈에 이해하도록.</h2>
        </div>
        <p>사진 한 장에 무엇을 보여줄지부터 정합니다. 음식이라면 양과 구성, 생활용품이라면 실제로 놓고 쓰는 모습을 먼저 보여주는 식입니다.</p>
      </div>
      <div class="ig-summary">
        <article class="ig-stat">
          <div class="eyebrow">Owned power pages</div>
          <strong>8개</strong>
          <p>그느드컴퍼니 직영 인스타 파워페이지</p>
        </article>
        <article class="ig-stat">
          <div class="eyebrow">Total followers</div>
          <strong>221만</strong>
          <p>전체 팔로워 합계</p>
        </article>
      </div>
      <ul class="ig-list" id="ig-pages" aria-label="직영 파워페이지 8개" hidden></ul>
      <div class="ig-gallery" id="ig-gallery" hidden></div>
      <div class="ig-pack">
        <div class="flex">
          <h3>여러 지면에 함께 소개할 때</h3>
          <span class="small">파워페이지 묶음 할인 · VAT 별도</span>
        </div>
        <div class="discounts">
          <div><span>2개 지면</span><strong>10%</strong></div>
          <div><span>3개 지면</span><strong>15%</strong></div>
          <div><span>4개 이상</span><strong>20%</strong></div>
        </div>
        <p class="small" style="margin-top:18px">직영 파워페이지 외에도 보유 채널을 함께 검토해 상품과 독자가 잘 맞는 지면을 골라 드립니다.</p>
      </div>
      <div class="flex ig-bottom">
        <a class="button lime" href="./sns-products.html?client=1">8개 지면과 게시 상품 보기 <span aria-hidden="true">↗</span></a>
        <a class="link" href="https://pf.kakao.com/_xezeMn" target="_blank" rel="noopener">그느드컴퍼니 카카오톡</a>
      </div>
    </div>
  </section>

  <section class="section" id="packages">
    <div class="wrap">
      <div class="section-head">
        <div>
          <div class="eyebrow">06 &nbsp; / &nbsp; Packages</div>
          <h2>정해 둔 예산에서 시작하셔도 됩니다.</h2>
        </div>
        <p>50만 원부터 500만 원까지 네 가지 패키지가 있습니다. 이번에 준비하시는 행사와 필요한 게시 건수를 알려주시면 개별 진행 비용과 함께 비교해 드립니다.</p>
      </div>
      <div class="grid four" id="package-grid">
        <article class="package" data-budget="500000">
          <div class="eyebrow">Package 01</div>
          <h3>50만 <small>원</small></h3>
          <div class="package-info"><a href="./products.html?client=1">정가·건수·할인율 확인 ↗</a></div>
          <a class="link" href="#contact">50만 원 구성 문의</a>
        </article>
        <article class="package" data-budget="1500000">
          <div class="eyebrow">Package 02</div>
          <h3>150만 <small>원</small></h3>
          <div class="package-info"><a href="./products.html?client=1">정가·건수·할인율 확인 ↗</a></div>
          <a class="link" href="#contact">150만 원 구성 문의</a>
        </article>
        <article class="package" data-budget="2000000">
          <div class="eyebrow">Package 03</div>
          <h3>200만 <small>원</small></h3>
          <div class="package-info"><a href="./products.html?client=1">정가·건수·할인율 확인 ↗</a></div>
          <a class="link" href="#contact">200만 원 구성 문의</a>
        </article>
        <article class="package" data-budget="5000000">
          <div class="eyebrow">Package 04</div>
          <h3>500만 <small>원</small></h3>
          <div class="package-info"><a href="./products.html?client=1">정가·건수·할인율 확인 ↗</a></div>
          <a class="link" href="#contact">500만 원 구성 문의</a>
        </article>
      </div>
      <div class="flex package-foot">
        <span class="small">패키지 금액은 VAT 별도입니다.</span>
        <a class="link" href="./products.html?client=1">전체 상품과 패키지 비교</a>
      </div>
      <ol class="process" aria-label="진행 순서">
        <li><h4>상품 확인</h4><p>상품 주소와 고객층, 일정, 예산을 받습니다.</p></li>
        <li><h4>지면과 금액 협의</h4><p>어느 채널에 몇 건을 진행할지 정합니다.</p></li>
        <li><h4>원고 확인·게시</h4><p>준비한 내용을 검토한 뒤 합의한 지면에 게시합니다.</p></li>
        <li><h4>결과 확인</h4><p>진행 결과를 공유하고 상품별 기준에 따라 정산과 A/S를 안내합니다.</p></li>
      </ol>
    </div>
  </section>

  <section class="section white" id="terms">
    <div class="wrap">
      <div class="section-head">
        <div>
          <div class="eyebrow">07 &nbsp; / &nbsp; Payment &amp; support</div>
          <h2>언제 정산하고, 글이 삭제되면 어떻게 되나요?</h2>
        </div>
        <p>일반 배포와 핫딜은 시작 전에 정산합니다. 언론 PR과 상위노출은 각각 송출과 노출을 확인하신 뒤 정산합니다.</p>
      </div>
      <div class="grid three payment">
        <article><p>일반 배포·핫딜</p><strong>사전 정산</strong></article>
        <article><p>언론 PR</p><strong>송출 확인 후 정산</strong></article>
        <article><p>카페·블로그 상위노출</p><strong>노출 확인 후 정산</strong></article>
      </div>
      <div class="flex subhead">
        <h3>상품별 삭제·A/S 기준</h3>
        <span class="small">게시 지면에 따라 적용 기준이 다릅니다.</span>
      </div>
      <dl class="terms-table">
        <div>
          <dt>네이버 카페 일반 배포</dt>
          <dd>게시 후 <strong>1개월 내 삭제 시 1회 무상</strong>으로 재진행합니다. 링크를 삽입한 글은 제외됩니다.</dd>
        </div>
        <div>
          <dt>카페 핫딜</dt>
          <dd>게시 후 <strong>2시간 내 삭제 시 하위 등급</strong>으로 재진행합니다. 스탠다드는 제외됩니다.</dd>
        </div>
        <div>
          <dt>커뮤니티 핫딜</dt>
          <dd>
            <p>게시 후 <strong>3시간 내 삭제 시 하위 커뮤니티</strong>로 재진행합니다.</p>
            <p>조회수가 1,000회 이상이면서 게시 후 1시간 이상 지난 글은 A/S가 불가합니다.</p>
          </dd>
        </div>
        <div>
          <dt>커뮤니티별 예외</dt>
          <dd>
            <p>루리웹·에펨·아카라이브는 게시 후 1시간이 지나면 A/S가 불가합니다.</p>
            <p>더쿠·뽐뿌·인스티즈는 A/S가 불가합니다.</p>
          </dd>
        </div>
        <div>
          <dt>커뮤니티 일반 배포</dt>
          <dd>게시 후 24시간을 기준으로 A/S를 적용합니다.</dd>
        </div>
        <div>
          <dt>무료 추가 게시분</dt>
          <dd>1+1 혜택으로 추가하는 무료 게시글은 A/S에서 제외됩니다.</dd>
        </div>
        <div>
          <dt>별도 비용</dt>
          <dd>장수왕 구매비는 별도입니다. 제안서에 표시한 상품 금액은 모두 VAT 별도입니다.</dd>
        </div>
      </dl>
      <div class="refund">
        <h3>환불 기준</h3>
        <div id="refund-copy"></div>
        <a class="link" href="./products.html?client=1">상품별 환불 조건 확인</a>
      </div>
    </div>
  </section>

  <section class="close" id="sample">
    <div class="wrap">
      <div class="eyebrow">08 &nbsp; / &nbsp; Your first sample</div>
      <h2>대표님 상품으로 쓴 원고 한 편을 먼저 읽어보세요.</h2>
      <p>상품 링크와 가장 알리고 싶은 장점 한 가지를 보내주세요. 어떤 분께 어떤 이야기로 소개하면 좋을지 원고와 기획에 담아 드리겠습니다.</p>
      <div class="actions">
        <a class="button" href="https://tally.so/r/GezMLZ?source=outbound" target="_blank" rel="noopener">무료 샘플 신청하기 <span aria-hidden="true">↗</span></a>
        <a class="button outline" href="tel:18009014">전화 상담 1800-9014</a>
      </div>
      <p class="small">신청 후 24시간 내 맞춤 원고·기획 샘플 1건 무료 · 계약 의무 없음</p>
    </div>
  </section>

  <section class="contacts" id="contact">
    <div class="wrap">
      <div class="section-head">
        <div>
          <div class="eyebrow">Contact</div>
          <h2>진행하실 상품에 맞춰 연락 주세요.</h2>
        </div>
        <p>어느 채널부터 시작할지 고민되시면 상품 링크만 보내주셔도 됩니다. 자료를 살펴보고 먼저 해볼 만한 일부터 말씀드리겠습니다.</p>
      </div>
      <div class="spcards">
        <div class="grid two">
          <article class="contact-card">
            <img src="./assets/img/cards/card-jang.jpg" width="1000" height="1250" alt="강한사람들 장지선 팀장 명함, 대표전화 1800-9014, 휴대전화 010-9284-9609" loading="lazy" decoding="async">
            <div class="contact-body">
              <h3>강한사람들 · 장지선 팀장</h3>
              <p>네이버 카페·검색·언론 PR</p>
              <a class="email" href="mailto:wkdwltjs26@strongpeople.co.kr">wkdwltjs26@strongpeople.co.kr</a>
              <a class="button" href="https://pf.kakao.com/_dMQyG" target="_blank" rel="noopener">강한사람들 카카오톡 <span aria-hidden="true">↗</span></a>
            </div>
          </article>
          <article class="contact-card">
            <img src="./assets/img/cards/card-park.jpg" width="1000" height="1250" alt="그느드컴퍼니 박지현 팀장 명함, 대표전화 1800-9014, 휴대전화 010-2878-4616" loading="lazy" decoding="async">
            <div class="contact-body">
              <h3>그느드컴퍼니 · 박지현 팀장</h3>
              <p>인스타그램·SNS</p>
              <a class="email" href="mailto:qkrwl6309@strongpeople.co.kr">qkrwl6309@strongpeople.co.kr</a>
              <a class="button" href="https://pf.kakao.com/_xezeMn" target="_blank" rel="noopener">그느드컴퍼니 카카오톡 <span aria-hidden="true">↗</span></a>
            </div>
          </article>
        </div>
      </div>
      <div class="flex contact-line">
        <address>서울 영등포구 당산로 49길 22 현대리버사이드 2층 (당산역 도보 3분)</address>
        <a class="phone" href="tel:18009014">1800-9014</a>
      </div>
    </div>
  </section>
</main>

<footer class="footer">
  <div class="wrap flex">
    <span>© (주)강한사람들 · 그느드컴퍼니</span>
    <div class="actions">
      <a href="./index.html?client=1">회사 소개 ↗</a>
      <a href="./products.html?client=1">전체 상품 ↗</a>
      <a href="#top">맨 위로 ↑</a>
    </div>
  </div>
</footer>

<script>
(function(){
  'use strict';
  const byId = id => document.getElementById(id);
  const format = value => new Intl.NumberFormat('ko-KR').format(value);
  const type = byId('deal-type');
  const quantity = byId('quantity');
  function readQuantity(){
    return Math.max(1,Math.min(9999,Math.floor(Number(quantity.value)||1)));
  }
  function calculate(commit){
    const count = readQuantity();
    const unit = Number(type.value);
    const community = type.selectedIndex === 4;
    if(commit) quantity.value = String(count);
    byId('formula').textContent = format(unit)+'원 × '+format(count)+'건';
    byId('estimate').textContent = format(unit*count)+'원'+(community?'~':'');
    byId('estimate-note').textContent = community
      ? 'VAT 별도 · 커뮤니티별 시작 단가로 계산한 금액입니다.'
      : 'VAT 별도 · 선택한 카페 등급의 게시 비용입니다.';
    byId('minus').disabled = count<=1;
    byId('plus').disabled = count>=9999;
  }
  byId('calculator').addEventListener('submit',event=>{
    event.preventDefault();
    calculate(true);
  });
  type.addEventListener('change',()=>calculate(true));
  quantity.addEventListener('input',()=>calculate(false));
  quantity.addEventListener('change',()=>calculate(true));
  byId('minus').addEventListener('click',()=>{
    quantity.value=String(readQuantity()-1);
    calculate(true);
  });
  byId('plus').addEventListener('click',()=>{
    quantity.value=String(readQuantity()+1);
    calculate(true);
  });
  calculate(true);

  const member = new URLSearchParams(location.search).get('m');
  if(member){
    document.querySelectorAll('.spcards').forEach(el=>el.hidden=true);
  }
  const clean = value => String(value||'').replace(/\s+/g,' ').trim();
  const excluded = new RegExp('^'+String.fromCharCode(0xC77C,0xBCA0));
  const forbidden = new RegExp(String.fromCharCode(0xC77C,0xBCA0)+'|대행사|도매|내부용|B2B|관리자|영업용|구글시트|노션','i');
  const safe = value => !!value && !forbidden.test(value);
  const isWeb = /^https?:$/.test(location.protocol);

  async function getSource(path){
    if(!isWeb) return null;
    const controller = new AbortController();
    const timer = setTimeout(()=>controller.abort(),8000);
    try{
      const response = await fetch(path,{
        credentials:'same-origin',
        signal:controller.signal
      });
      return response.ok ? await response.text() : null;
    }catch(error){
      return null;
    }finally{
      clearTimeout(timer);
    }
  }

  function addText(parent,tag,text,className){
    const el=document.createElement(tag);
    if(className) el.className=className;
    el.textContent=text;
    parent.appendChild(el);
    return el;
  }

  function renderReferences(raw){
    if(!raw) return;
    let data;
    try{data=JSON.parse(raw)}catch(error){return}
    const collections=[];
    const keys=['channel','channel_name','channelName','cafe','cafe_name','cafeName','site','platform','community','media','채널','카페명','매체'];
    const known=['cafe','hotdeal','thread','threads','blog','press','community','instagram','sns','카페','핫딜','스레드','블로그','언론'];
    function collect(value,depth){
      if(depth>6||!value||typeof value!=='object')return;
      if(Array.isArray(value)){
        const rows=value.filter(item=>item&&typeof item==='object'&&!Array.isArray(item));
        const appears=rows.some(row=>keys.some(k=>typeof row[k]==='string')||
          ['url','link','title','date','제목','링크'].some(k=>typeof row[k]==='string'));
        if(appears){
          collections.push(rows);
          return;
        }
        value.forEach(item=>collect(item,depth+1));
        return;
      }
      const entries=Object.entries(value);
      const named=entries.filter(([key])=>known.includes(key.toLowerCase()));
      (named.length?named:entries).forEach(([key,item])=>{
        if(!/meta|stats|summary|count|total|config/i.test(key))collect(item,depth+1);
      });
    }
    collect(data,0);
    const rows=collections.flat();
    if(!rows.length)return;
    const visible=rows.filter(row=>{
      const channel=keys.map(key=>row[key]).filter(v=>typeof v==='string');
      return !channel.some(name=>excluded.test(clean(name))) &&
        !Object.values(row).some(v=>typeof v==='string'&&excluded.test(clean(v)));
    });
    if(!visible.length)return;
    const target=byId('reference-count');
    target.replaceChildren();
    target.appendChild(document.createTextNode(format(visible.length)));
    addText(target,'small','건');
  }

  function readRecords(doc){
    const source=clean(doc.body.textContent);
    const candidates=[
      /크몽[^。]{0,45}?(?:누적\s*)?거래(?:\s*건수)?\s*[:·]?\s*([\d,]+\+?\s*건\+?)/,
      /크몽.{0,55}?(?:누적|거래)\s*([\d,]+\+?\s*건\+?)/,
      /크몽.{0,45}?([\d,]+\+?\s*건\+?)\s*(?:거래|진행|완료)/
    ];
    let result='';
    for(const expression of candidates){
      const match=source.match(expression);
      if(match){result=clean(match[1]);break}
    }
    const items=Array.from(doc.querySelectorAll('section,article,li,div,td')).map(el=>clean(el.textContent))
      .filter(t=>t.length<110&&safe(t));
    const transaction=items.filter(t=>/거래/.test(t)&&/[\d,]{3,}\s*\+?\s*건/.test(t))
      .sort((a,b)=>a.length-b.length)[0];
    const cumulative=items.filter(t=>/누적/.test(t)&&/[\d,]{3,}\s*\+?\s*건/.test(t))
      .sort((a,b)=>a.length-b.length)[0];
    const details=[];
    if(result)details.push('거래 '+result);
    else if(transaction){
      const number=transaction.match(/[\d,]{3,}\s*\+?\s*건\+?/);
      if(number)details.push('거래 '+number[0]);
    }
    if(cumulative){
      const number=cumulative.match(/[\d,]{3,}\s*\+?\s*건\+?/);
      if(number&&!details.some(value=>value.includes(number[0])))details.push('누적 '+number[0]);
    }
    if(details.length)byId('kmong-record').textContent=details.join(' · ');
  }

  function readPackages(doc){
    const nodes=Array.from(doc.querySelectorAll('tr,article,li,section,div,td'));
    const cards=Array.from(document.querySelectorAll('[data-budget]'));
    cards.forEach(card=>{
      const amount=Number(card.dataset.budget);
      const man=amount/10000;
      const amountRx=new RegExp('(?:^|[^0-9,])(?:'+man+'\\s*만\\s*원?|'+format(amount)+'\\s*원|'+amount+'\\s*원)(?=$|[^0-9])');
      const other=cards.filter(c=>c!==card).map(c=>Number(c.dataset.budget));
      const matches=nodes.map(node=>({node,text:clean(node.textContent)}))
        .filter(({text})=>text.length<700&&safe(text)&&amountRx.test(text)&&
          /[\d,]+\s*건/.test(text)&&/\d+(?:\.\d+)?\s*%/.test(text))
        .filter(({text})=>!other.some(value=>{
          const rx=new RegExp('(?:^|[^0-9,])(?:'+(value/10000)+'\\s*만\\s*원|'+format(value)+'\\s*원)(?=$|[^0-9])');
          return rx.test(text);
        }))
        .sort((a,b)=>a.text.length-b.text.length);
      for(const {node,text} of matches){
        let regular='';
        const struck=node.querySelector('s,del,strike,[class*="original"],[class*="regular"],[class*="before"],[class*="old-price"]');
        const priceRx=/[\d,]+(?:\.\d+)?\s*(?:만\s*)?원/;
        if(struck){
          const match=clean(struck.textContent).match(priceRx);
          if(match)regular=match[0];
        }
        if(!regular){
          const exact=text.match(/(?:정가|정상가|기존가|개별\s*합계|정상\s*금액)\s*[:·]?\s*([\d,]+(?:\.\d+)?\s*(?:만\s*)?원)/);
          if(exact)regular=exact[1];
        }
        const discounts=Array.from(text.matchAll(/\d+(?:\.\d+)?\s*%/g),m=>m[0]);
        const discountMatch=text.match(/(?:할인율|할인)\s*[:·]?\s*(\d+(?:\.\d+)?\s*%)|(\d+(?:\.\d+)?\s*%)\s*(?:할인|절감)/);
        const discount=discountMatch?(discountMatch[1]||discountMatch[2]):discounts.length===1?discounts[0]:'';
        const counts=Array.from(text.matchAll(/(?:(?:네이버\s*)?카페(?:\s*(?:후기|배포|시딩|핫딜))?|커뮤니티(?:\s*핫딜)?|인스타(?:그램)?|블로그(?:\s*배포)?|스레드|핫딜|언론(?:\s*PR)?|총|합계)?\s*[\d,]+\s*건/g),m=>clean(m[0]));
        if(!regular||!discount||!counts.length)continue;
        const info=card.querySelector('.package-info');
        info.replaceChildren();
        addText(info,'div','정가 '+regular);
        [...new Set(counts)].forEach(count=>addText(info,'div',count));
        addText(info,'div',discount+' 할인','saving');
        break;
      }
    });
  }

  function readTerms(doc){
    const fragments=Array.from(doc.querySelectorAll('li,p,dd,td,tr,div,small,span'))
      .map(el=>clean(el.textContent)).filter(t=>t.length>5&&t.length<240&&safe(t));
    const refunds=[...new Set(fragments.filter(t=>/환불/.test(t)&&
      /가능|불가|공제|차감|잔여|미진행|반환|정산|취소|제외|환급|진행분|환불됩니다|환불해/.test(t)&&
      !/https?:|@|문의하기|[?？]$/.test(t)))].sort((a,b)=>a.length-b.length);
    const selected=refunds.filter((text,index)=>!refunds.slice(0,index).some(shorter=>text.includes(shorter)));
    if(selected.length){
      const container=byId('refund-copy');
      selected.slice(0,6).forEach(value=>addText(container,'p',value));
    }
    const grade=fragments.filter(t=>/등급/.test(t)&&/회원\s*수|활성도|활동량|조회수|규모|영향력|반응|방문자/.test(t)&&
      /카페|핫딜/.test(t)&&t.length<155&&!/삭제|환불|A\/S/.test(t))
      .sort((a,b)=>a.length-b.length)[0];
    if(grade)byId('grade-rule').textContent=grade;
  }

  function readAdditionalPrices(doc){
    const nodes=Array.from(doc.querySelectorAll('tr,article,li,div,td'));
    document.querySelectorAll('[data-product]').forEach(slot=>{
      const keyword=slot.dataset.product.replace(/\s/g,'');
      const possible=nodes.map(el=>clean(el.textContent))
        .filter(t=>t.length<160&&safe(t)&&t.replace(/\s/g,'').includes(keyword)&&/[\d,]{4,}\s*원/.test(t))
        .sort((a,b)=>a.length-b.length);
      for(const item of possible){
        const numbers=[...new Set(Array.from(item.matchAll(/(?:\d{1,3}(?:,\d{3})+|\d{4,})\s*원\s*(?:~|부터)?/g),m=>clean(m[0])))];
        if(numbers.length===1){
          const price=addText(slot,'strong',numbers[0]);
          price.style.display='block';
          price.style.marginTop='12px';
          price.style.color='var(--green)';
          break;
        }
      }
    });
  }

  function readInstagram(doc){
    const handles=new Set();
    const igLinks=Array.from(doc.querySelectorAll('a[href*="instagram.com/"]'));
    igLinks.forEach(link=>{
      try{
        const url=new URL(link.getAttribute('href'),'https://www.instagram.com/');
        const path=url.pathname.split('/').filter(Boolean);
        if(path.length!==1||!/^[a-zA-Z0-9._]{2,30}$/.test(path[0]))return;
        if(/^(p|reels?|stories|explore|accounts|direct|share|tv)$/i.test(path[0]))return;
        const parent=link.closest('tr,article,li,section')||link.parentElement;
        const context=clean(parent&&parent.textContent);
        if(/제휴|외부|협력|타사/.test(context)&&!/직영/.test(context))return;
        handles.add('@'+path[0]);
      }catch(error){}
    });
    if(handles.size===8){
      const list=byId('ig-pages');
      handles.forEach(handle=>addText(list,'li',handle));
      list.hidden=false;
    }
    const gallery=byId('ig-gallery');
    const used=new Set();
    Array.from(doc.querySelectorAll('img')).forEach(img=>{
      const path=img.getAttribute('src')||img.getAttribute('data-src')||'';
      if(!/^(?:\.\/|\/)?assets\/img\/insights\/[^?#]+\.(?:png|jpe?g|webp)(?:\?[^#]*)?$/i.test(path))return;
      const parent=img.closest('figure')||img.parentElement;
      const caption=clean([img.getAttribute('alt'),img.getAttribute('title'),parent&&parent.querySelector('figcaption')?.textContent].filter(Boolean).join(' '));
      if(!safe(caption)||/릴스|reels?|1[.,]?[24]\s*천|1[, ]?[24]00/i.test(caption+' '+path))return;
      if(!/도달|프로필|팔로워|계정\s*활동|조회/.test(caption))return;
      if(!/(?:\d+(?:\.\d+)?\s*만|[1-9]\d{1,2}(?:,\d{3})+|[1-9]\d{4,})/.test(caption))return;
      const relative='./'+path.replace(/^(?:\.\/|\/)/,'');
      if(used.has(relative)||used.size>=6)return;
      used.add(relative);
      const figure=document.createElement('figure');
      const photo=document.createElement('img');
      photo.loading='lazy';
      photo.decoding='async';
      photo.alt='직영 인스타 파워페이지의 게시 성과 화면';
      photo.addEventListener('error',()=>{
        figure.remove();
        if(!gallery.children.length)gallery.hidden=true;
      },{once:true});
      photo.src=relative;
      figure.appendChild(photo);
      addText(figure,'figcaption','인스타그램 게시 성과');
      gallery.appendChild(figure);
      gallery.hidden=false;
    });
  }

  function loadCommon(doc){
    const scripts=doc?Array.from(doc.querySelectorAll('script[src]')):[];
    ['track','member','cta'].forEach(name=>{
      const path='assets/'+name+'.js';
      const match=scripts.find(el=>{
        const src=el.getAttribute('src')||'';
        return src.split('?')[0].replace(/^(?:\.\/|\/)/,'')===path;
      });
      const script=document.createElement('script');
      const original=match?match.getAttribute('src'):'';
      const query=original.includes('?')?'?'+original.split('?').slice(1).join('?'):'';
      script.src='./'+path+query;
      script.async=false;
      document.body.appendChild(script);
    });
  }

  async function initialize(){
    let doc=null;
    try{
      const source=await getSource('./products.html?client=1');
      if(source){
        const template=document.createElement('template');
        template.innerHTML=source;
        doc=template.content;
        const base=document.createElement('div');
        const copy=doc.cloneNode(true);
        copy.querySelectorAll('script,style,noscript,template,svg,iframe').forEach(el=>el.remove());
        base.appendChild(copy);
        const view={
          body:base,
          querySelectorAll:selector=>base.querySelectorAll(selector)
        };
        [readRecords,readPackages,readTerms,readAdditionalPrices,readInstagram].forEach(fn=>{
          try{fn(view)}catch(error){}
        });
      }
    }catch(error){
    }finally{
      loadCommon(doc);
    }
  }
  getSource('./references_data.json').then(renderReferences).catch(()=>{});
  initialize().catch(()=>{});
})();
</script>
</body>
</html>[원 브리프 — 확정 팩트는 그대로 지킨다. 파일 읽기 관련 지시는 무시]
너는 (주)강한사람들 / 그느드컴퍼니의 "전체 마케팅 상품 마스터 제안서"(일반 업체용) HTML 1장을 백지에서 설계·작성한다. 파일명은 proposal-codex-t1.html (저장소 루트). 파일은 네가 쓰지 말고, 최종 답변으로 HTML 전체만 출력한다(코드펜스·설명 금지, <!DOCTYPE html> 로 시작해 </html> 로 끝).

[읽기 허용 범위]
products.html(단가·패키지·실적 정본), references_data.json, followers.json, data.json, assets/ (이미지, track.js, member.js, cta.js 와 cta.js 가 불러오는 파일). 
금지: proposal*.html (proposal.html, proposal-v2.html, proposal-opus-t1.html 포함) 와 그 HTML/CSS 디자인은 절대 열지 않는다. 다른 *.html 의 디자인도 베끼지 않는다.
파일이 크니 필요한 부분만 검색해서 읽는다.

[설계] 레이아웃·비주얼·섹션 순서·인터랙션·카피는 완전 자유, 최고 수준으로. 실제 영업 대표가 고객사 대표에게 보내는 사람 말투. AI 말투·번역투·면책투·과장 대구법("~가 아니라 ~", "~하지 마세요" 훈계, 솔루션/최적화/전환율/인사이트 같은 추상어 남발) 금지. 첫 문장은 손실·불편·결론. body { word-break: keep-all; overflow-wrap: break-word }. 문장 중간을 <br>로 토막 내지 않는다. CSS/JS는 파일 안 인라인. 외부 프레임워크 금지(웹폰트 CDN은 가능). 모바일 390px 과 PC 1440px 모두 가로 넘침 0, 콘솔 에러 0.

[확정 팩트 — 1개도 누락·왜곡 금지]
1. 실적/신뢰: 크몽 평점 4.8 · 거래/누적 건수(products.html 값 그대로), 진행 사례(references_data.json 기준. index.html 과 동일하게 /^일베/ 채널은 제외. '일베' 글자가 HTML 어디에도 나오면 안 된다), 보유 채널: 인스타 파워페이지 직영 8개 + 기타 보유 채널, 네이버 카페 제휴·진행 망 3,000+ ("직접 운영/소유" 표현 금지).
2. 상품·단가(VAT 별도, products.html 정본):
 - 네이버 카페 후기/시딩: 일반 13,000원~, 고위험 업종(병의원·금융·보험·법률·창업 등)은 별도 단가 30,000/35,000/40,000원 명시, 원고 수정 2회 무료
 - 카페 확장 3종(2단계 전환형 · SNS 확산형 · 정보공유형): 네이버 카페 섹션 바로 아래 배치. 일수·'시차' 표기 금지
 - 핫딜: 스탠다드 39,000 / 디럭스 49,000 / 골드 59,000 / 로얄(맘이베베) 89,000 / 커뮤니티 핫딜 50,000원~. 네이버 쇼핑 최저가 필수 아님. 등급 기준 1줄 설명(정본 근거)
 - 스레드(파워스레드 등), 블로그 배포(15,000원, 원고 미포함 명시), 언론 PR(송출 확인 후 정산, 기사화 성과 필요), 인스타 파워페이지(묶음 할인 2개 10% / 3개 15% / 4개 이상 20%, 직영 8개 지면과 assets/img/insights 캡처. 릴스 1.4천·1.2천 같은 약한 수치가 보이는 캡처·문구는 쓰지 않는다. 캡처는 반드시 이미지를 보고/정본 캡션을 확인해 화면에 있는 숫자만 말하고, 확인 못 하면 숫자를 쓰지 않는다. 전체 팔로워 합계 221만), 상위노출(노출 확인 후 정산)
 - 1+1 혜택: 계약 건수만큼 하위 등급 / 삭제율 낮은 별도 카페 무료 1건 추가. '반값 단가'로 오해할 문구 금지. 무료 추가분은 A/S 제외
 - 패키지 4구간 50만 / 150만 / 200만 / 500만 원: 정가·건수·할인율을 products.html 정본 그대로
3. 정산·환불·A/S (환불 조건은 products.html 에 있는 내용만 옮긴다):
 - 정산: 일반 배포·핫딜은 사전 정산 / 언론 PR은 송출 확인 후 정산 / 카페·블로그 상위노출은 노출 확인 후 정산. 전부 사전 정산처럼 쓰지 말 것
 - A/S: 카페 1개월 내 삭제 1회 무상(링크 삽입 글 제외) / 카페 핫딜 2시간 내 삭제 시 하위 등급 재진행(스탠다드 제외) / 루리웹·에펨·아카라이브 1시간 이후 A/S 불가 / 커뮤니티 핫딜 3시간 내 삭제 시 하위 커뮤니티로 재진행(조회수 1천 이상이면서 1시간 이상 지난 글은 불가) / 더쿠·뽐뿌·인스티즈 A/S 불가 / 커뮤니티 일반배포 24시간 기준 / 장수왕 구매비 별도
4. 연락처·기술:
 - 강한사람들 카톡 https://pf.kakao.com/_dMQyG / 그느드(인스타) 카톡 https://pf.kakao.com/_xezeMn / 전화 1800-9014(tel:) / 무료 샘플 https://tally.so/r/GezMLZ?source=outbound ("신청 후 24시간 내 맞춤 원고·기획 샘플 1건 무료 · 계약 의무 없음")
 - 주소는 '서울 영등포구 당산로 49길 22 현대리버사이드 2층 (당산역 도보 3분)' 하나만. 이메일은 @strongpeople.co.kr 만(wkdwltjs26@ 네이버·검색·언론, qkrwl6309@ 인스타·SNS). 김포 주소·strongpeople-ad.com 금지. 클라이언트 실명 노출 금지
 - 하단 명함 2종: assets/img/cards/card-jang.jpg, card-park.jpg (이미지를 확인해 alt 작성). member.js 가 ?m= 일 때 숨기도록 감싸는 요소에 class="spcards" 사용
 - <meta name="robots" content="noindex, nofollow">
 - assets/track.js, assets/member.js, assets/cta.js 를 로드(버전 쿼리는 products.html 방식). cta.js 가 이 파일에 무엇을 삽입하는지 읽고 중복 버튼·레이아웃 깨짐이 없게 설계
 - 저장소 내부 링크는 ./ 상대경로 + ?client=1 (cafe.html, index.html, press.html, references.html?tab=cafe|hotdeal|thread|blog|press, sns-products.html, products.html). 구글시트·노션 링크 금지. 화면 문구에 HTML 파일명·B2B 대행사 단가·내부 운영 메모 노출 금지

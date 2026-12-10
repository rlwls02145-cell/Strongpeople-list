# 강한사람들 단가표 (GitHub Pages)

| 페이지 | 내용 | 원본 시트 |
| --- | --- | --- |
| `index.html` | 핫딜·커뮤니티 채널 단가표 | 카페리스트 총정리 → `핫딜,커뮤니티단가는 해당탭만 적용됩니다` |
| `press.html` | 언론사 매체 단가표 (업종 11종 · 261건) | `SPA_언론사 매체 리스트2` → `*총 가격 리스트*` |
| `cafe.html` | 카페 총정리 (3,076곳 · 단가 169건) | `강한사람들_카페리스트(총정리)` 전체 공개 탭 |
| `products.html` | 마케팅 상품 소개서 (5개 분야 23개 상품 · 목적별 추천) | 노션 「강한사람들 마케팅 진행상품」 |

주소

- https://rlwls02145-cell.github.io/Strongpeople-list/
- https://rlwls02145-cell.github.io/Strongpeople-list/press.html
- https://rlwls02145-cell.github.io/Strongpeople-list/cafe.html
- https://rlwls02145-cell.github.io/Strongpeople-list/products.html

## 공통 기능

- 모바일 카드형 / PC 와이드 표형 자동 전환 (표/카드 버튼으로 수동 전환)
- 검색 · 업종/등급/단가대 필터 · 정렬
- `[- 1 +]` 인라인 수량 조절 견적 장바구니 (모바일 하단 바 / PC 우측 고정)
- 캡처용 영수증 견적표 · 텍스트 복사 (VAT 별도 / 포함 자동 계산)
- 다크 모드 자동 대응

`products.html`은 단가표가 아니라 상품 소개서(디지털 브로셔)입니다. 장바구니·견적 계산 없이 목적별 추천, 분야별 상품 카드, 상세 패널, 키워드 검색만 제공합니다.

## 데이터 갱신

시트가 바뀌면 아래 스크립트가 두 JSON을 다시 만듭니다 (구글시트는 공개 읽기).

```bash
python3 tools/refresh.py          # press_data.json / cafe_data.json 재생성
python3 tools/refresh.py --push   # 재생성 후 GitHub에 반영 (1~2분 뒤 페이지 적용)
```

- `index.html`의 `data.json`은 기존 Apps Script(`apps_script_Code.gs`)가 계속 갱신합니다.
- `cafe.html`의 발행 가능 여부는 시트에서 매일 11:30 갱신되므로, 그 뒤에 `refresh.py`를 돌리면 최신 상태가 반영됩니다.

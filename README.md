# 와인 수입 시장 대시보드 (HS 2204)

관세청 「품목별 국가별 수출입실적(GW)」 API로 HS 2204(포도주) 10단위 품목별·국가별 수입 실적을 모아 보여주는 대시보드입니다.

## 구성
| 경로 | 역할 |
|---|---|
| `index.html` | 대시보드 (GitHub Pages로 서비스) |
| `data/wine_imports.csv` | 누적 DB: 월 × 10단위 품목 × 국가 (2000-01부터) |
| `data/meta.json` | 마지막 갱신 시각, 최신 월 |
| `collector/fetch.py` | 수집기. DB가 없으면 전체, 있으면 최근 6개월만 다시 받음 |
| `.github/workflows/update-data.yml` | 매주 월요일과 매월 16~18일에 자동 실행 |

## 화면
- **시장 개요**: 기준월 누계(YTD) KPI, 주목 신호, 원산지국 순위, 카테고리 믹스, 국가별 카테고리 표, 월별 추이, 벌크 와인. 나라를 누르면 국가 상세로 이동
- **심층 분석**: 국가 순위, 연도별, 단가, 종류, 기회 국가, 계절성 (품목 필터, 누계/최근 12개월 선택)
- **지도**: 원산지국별 금액 점유율
- 한국어/영어 전환, 전월비·원화 표시, 기준월 표를 엑셀용 CSV로 받기

물량은 순중량을 1kg=1L로 보고 750ml 병으로 환산합니다. 원화는 접속할 때 frankfurter.dev(유럽중앙은행 환율)에서 받은 환율 하나를 전 기간에 적용합니다.
이 저장소와 페이지는 공개이므로 회사 매출·마진 같은 내부 자료를 넣지 않습니다.

## 설정
1. 저장소 **Settings → Secrets and variables → Actions → New repository secret**
   - Name: `DATA_GO_KR_KEY`, Value: 공공데이터포털 일반 인증키(Decoding)
2. **Settings → Pages** → Source: `Deploy from a branch`, Branch: `main` / `(root)`
3. **Actions** 탭 → "관세청 와인 수입 데이터 자동 수집" → **Run workflow**로 한 번 시험 실행

## 로컬에서 수집
```powershell
$env:DATA_GO_KR_KEY = "<인증키>"
python collector/fetch.py
```

## 데이터 안내
- 수입 금액은 CIF 과세가격(USD), 중량은 순중량(kg), 국가는 원산지 기준입니다.
- 관세청은 매월 15일 무렵 전월까지의 정정분을 반영합니다. 그래서 수집기는 매번 최근 6개월을 다시 받아 덮어씁니다.

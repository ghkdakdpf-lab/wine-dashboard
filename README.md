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

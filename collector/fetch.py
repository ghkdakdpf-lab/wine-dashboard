"""관세청 품목별 국가별 수출입실적(GW) → data/wine_imports.csv 누적 수집기 (HS 2204, 10단위).

- 처음 실행: 2000-01부터 지금까지 전부 받아 DB(CSV)를 만듭니다.
- 이후 실행: 마지막 달 기준 최근 REFRESH_MONTHS개월만 다시 받아 덮어씁니다
  (최근 수치는 잠정치라 매월 15일경 수정될 수 있기 때문).
- API 키는 환경변수 DATA_GO_KR_KEY 에서 읽습니다 (코드/저장소에 넣지 않음).
표준 라이브러리만 사용합니다.
"""
import csv
import datetime as dt
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ENDPOINT = "https://apis.data.go.kr/1220000/nitemtrade/getNitemtradeList"
# 6단위로 조회하면 10단위 세부품목이 국가별로 나옵니다.
HS6 = ["220410", "220421", "220422", "220429", "220430"]
START = (2000, 1)
REFRESH_MONTHS = 6
FIELDS = ["ym", "hs10", "item", "cc", "country", "imp_kg", "imp_usd"]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "wine_imports.csv")
META = os.path.join(ROOT, "data", "meta.json")


def call(key, hs, s, e):
    q = urllib.parse.urlencode({"serviceKey": key, "strtYymm": s, "endYymm": e, "hsSgn": hs})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(ENDPOINT + "?" + q, timeout=60) as r:
                root = ET.fromstring(r.read())
            code = root.findtext("header/resultCode")
            if code is None:  # 인증/트래픽 오류는 다른 XML 구조로 옴
                raise RuntimeError(ET.tostring(root, encoding="unicode")[:300])
            if code != "00":
                raise RuntimeError("API %s: %s" % (code, root.findtext("header/resultMsg")))
            rows = []
            for it in root.iter("item"):
                ym = it.findtext("year") or ""
                if ym == "총계" or (it.findtext("statCd") or "-") == "-":
                    continue
                kg, usd = int(it.findtext("impWgt") or 0), int(it.findtext("impDlr") or 0)
                if kg == 0 and usd == 0:
                    continue  # 수출만 있는 행
                rows.append({
                    "ym": ym.replace(".", "-"),
                    "hs10": it.findtext("hsCd"),
                    "item": it.findtext("statKor"),
                    "cc": it.findtext("statCd"),
                    "country": it.findtext("statCdCntnKor1"),
                    "imp_kg": kg,
                    "imp_usd": usd,
                })
            return rows
        except Exception as ex:  # noqa: BLE001
            if attempt == 3:
                raise
            print("  retry (%s)" % ex, file=sys.stderr)
            time.sleep(5 * (attempt + 1))


def months_back(y, m, n):
    t = y * 12 + (m - 1) - n
    return t // 12, t % 12 + 1


def year_windows(start, end):
    """[start, end] 를 1년 이내 구간들로 자릅니다 (API 제한)."""
    (y, m), out = start, []
    while (y, m) <= end:
        ey, em = (y, 12) if y < end[0] else end
        out.append(("%04d%02d" % (y, m), "%04d%02d" % (ey, em)))
        y, m = y + 1, 1
    return out


def main():
    key = os.environ.get("DATA_GO_KR_KEY")
    if not key:
        sys.exit("DATA_GO_KR_KEY 환경변수가 없습니다.")
    today = dt.date.today()
    end = (today.year, today.month)

    existing = []
    if os.path.exists(DB):
        with open(DB, encoding="utf-8") as f:
            existing = list(csv.DictReader(f))
    if existing:
        last = max(r["ym"] for r in existing)
        ly, lm = int(last[:4]), int(last[5:7])
        start = months_back(ly, lm, REFRESH_MONTHS - 1)
    else:
        start = START
    cutoff = "%04d-%02d" % start
    print("수집 구간: %s ~ %04d-%02d" % (cutoff, *end))

    fresh = []
    for s, e in year_windows(start, end):
        for hs in HS6:
            rows = call(key, hs, s, e)
            print("  %s %s~%s: %d행" % (hs, s, e, len(rows)))
            fresh.extend(rows)
            time.sleep(0.3)

    kept = [r for r in existing if r["ym"] < cutoff]
    allrows = kept + fresh
    allrows.sort(key=lambda r: (r["ym"], r["hs10"], r["cc"]))
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(allrows)
    text = buf.getvalue()
    old = open(DB, encoding="utf-8").read() if os.path.exists(DB) else None
    if text == old:
        print("변경 없음: 새 데이터가 아직 없습니다.")
        return
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    with open(DB, "w", encoding="utf-8", newline="") as f:
        f.write(text)

    latest = max(r["ym"] for r in allrows)
    kst = dt.datetime.now(dt.timezone(dt.timedelta(hours=9)))
    with open(META, "w", encoding="utf-8") as f:
        json.dump({"updated": kst.strftime("%Y-%m-%d %H:%M"),
                   "first_month": min(r["ym"] for r in allrows),
                   "latest_month": latest, "rows": len(allrows)}, f, ensure_ascii=False)
    print("완료: %d행 (최신 %s)" % (len(allrows), latest))


if __name__ == "__main__":
    main()

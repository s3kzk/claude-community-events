"""ハンズオン「手元のファイルを片づける」のサンプル一式（すべて架空）を作り、sample.zip にまとめる。

    python3 make_sample.py

乱数の種を固定しているので、何度実行しても同じ中身になる。
"""

import csv
import datetime as dt
import io
import random
import shutil
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "sample"
ZIP = HERE / "sample.zip"

SHOP = "しじみ堂（架空のパン屋）"
PRODUCTS = [
    ("しじみパン", 220),
    ("塩バターロール", 180),
    ("あんぱん", 200),
    ("カレーパン", 250),
    ("食パン（1斤）", 380),
    ("季節のタルト", 420),
]
# 月ごとの客足の波（1月〜12月）。夏と年末が多い
SEASON = [0.8, 0.8, 1.0, 1.0, 1.1, 1.0, 1.1, 1.3, 1.0, 1.0, 1.1, 1.4]

DOCUMENTS = [
    ("scan0001.txt", "請求書", "2026-04-15", "山陰文具株式会社（架空）", "コピー用紙 A4 10箱", "38,500円"),
    ("invoice_final_v2.txt", "請求書", "2026-05-31", "宍道湖ベーカリー資材（架空）", "小麦粉 25kg × 4袋", "52,800円"),
    ("new document.txt", "議事録", "2026-04-02", "定例ミーティング", "春の新商品とチラシの配布先", ""),
    ("copy of mtg.txt", "議事録", "2026-06-10", "夏のイベント出店の打ち合わせ", "出店場所・人手・仕込みの量", ""),
    ("doc(3).txt", "見積書", "2026-05-20", "松江看板製作所（架空）", "店頭の看板の作り直し", "132,000円"),
    ("IMG_memo.txt", "議事録", "2026-07-01", "アルバイトの面談", "夏休みのシフトの希望", ""),
    ("untitled.txt", "請求書", "2026-06-30", "出雲青果（架空）", "季節のタルト用の果物", "27,940円"),
    ("tmp_estimate.txt", "見積書", "2026-07-12", "山陰冷機サービス（架空）", "冷蔵ショーケースの点検", "18,700円"),
    ("SCAN_20260803.txt", "請求書", "2026-08-03", "山陰文具株式会社（架空）", "包装紙と紙袋", "21,450円"),
    ("meeting notes.txt", "議事録", "2026-09-05", "年末商戦の打ち合わせ", "予約の受け方と営業時間", ""),
]


def sales_rows():
    rng = random.Random(20270127)
    day = dt.date(2026, 1, 1)
    while day.year == 2026:
        if day.weekday() != 1:  # 火曜定休
            weekend = 1.3 if day.weekday() >= 5 else 1.0
            for name, price in PRODUCTS:
                base = {"しじみパン": 18, "食パン（1斤）": 12, "季節のタルト": 5}.get(name, 10)
                qty = max(0, round(rng.gauss(base * SEASON[day.month - 1] * weekend, base * 0.25)))
                if qty:
                    yield [day.isoformat(), name, qty, price, qty * price]
        day += dt.timedelta(days=1)


def write_sales(path: Path):
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\r\n")
    w.writerow(["日付", "商品", "数量", "単価", "売上"])
    w.writerows(sales_rows())
    # Excel で文字化けしないよう BOM 付き UTF-8 で書く
    path.write_text(buf.getvalue(), encoding="utf-8-sig", newline="")


def write_document(path: Path, kind, date, party, subject, amount):
    y, m, d = date.split("-")
    lines = [f"{kind}", "", f"日付: {int(y)}年{int(m)}月{int(d)}日"]
    if kind == "議事録":
        lines += [f"件名: {party}", f"話したこと: {subject}", "出席: 店長・副店長・スタッフ2名", "", "（この文書は架空のサンプルです）"]
    else:
        lines += [f"宛先: {SHOP}", f"発行元: {party}", f"内容: {subject}", f"金額: {amount}（税込）", "", "（この文書は架空のサンプルです）"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "sales").mkdir(parents=True)
    (OUT / "documents").mkdir()
    write_sales(OUT / "sales" / "sales-2026.csv")
    for fname, *rest in DOCUMENTS:
        write_document(OUT / "documents" / fname, *rest)
    (OUT / "README.txt").write_text(
        f"{SHOP}のサンプルです。すべて架空のデータです。\n"
        "sales/     … 2026年1年分の売上（1日ごと・商品ごと）\n"
        "documents/ … 名前がばらばらの書類（請求書・見積書・議事録）\n",
        encoding="utf-8",
    )
    # 展開すると sample/ フォルダが1つできるようにまとめる。日付は固定して、作り直しても差分が出ないようにする
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob("*")):
            if p.is_file():
                info = zipfile.ZipInfo(str(p.relative_to(HERE)), date_time=(2027, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, p.read_bytes())
    rows = sum(1 for _ in open(OUT / "sales" / "sales-2026.csv", encoding="utf-8-sig")) - 1
    if rows < 1000:
        raise SystemExit(f"売上の行が少なすぎる: {rows}")
    print(f"sales rows={rows} documents={len(DOCUMENTS)} -> {ZIP.name}")


if __name__ == "__main__":
    main()

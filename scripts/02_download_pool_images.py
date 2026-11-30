"""
Script 2: Tải ảnh pool từ COCO val2017
Đọc pool_candidates.csv và tải về thư mục data/images/pool/
"""

import csv
import urllib.request
from pathlib import Path

POOL_CSV   = Path("d:/AI in action/K5-L2-Day16-Nhom102/data/pool_candidates.csv")
OUTPUT_DIR = Path("d:/AI in action/K5-L2-Day16-Nhom102/data/images/pool")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

with open(POOL_CSV, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

total = len(rows)
for i, row in enumerate(rows, 1):
    fname = row["file_name"]
    url   = row["coco_url"]
    dest  = OUTPUT_DIR / fname
    if dest.exists():
        print(f"[{i}/{total}] Đã có: {fname}")
        continue
    try:
        print(f"[{i}/{total}] Tải: {fname} ...", end=" ", flush=True)
        urllib.request.urlretrieve(url, dest)
        print("OK")
    except Exception as e:
        print(f"LỖI: {e}")

print(f"\n✅ Hoàn thành! Ảnh pool tại: {OUTPUT_DIR}")

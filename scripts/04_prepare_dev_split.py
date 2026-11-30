"""
Script 4: Tách tập dev (10 ảnh) hoàn toàn độc lập khỏi 50 ảnh pool.
- 5 ảnh dev dương tính: có ít nhất 1 người cực nhỏ (height < 20 px)
- 5 ảnh dev âm tính: có người nhưng không có người cực nhỏ (height >= 25 px)
- Đảm bảo image_id không trùng với data/pool_candidates.csv
"""

import csv
import json
import random
import urllib.request
from pathlib import Path

ROOT = Path(r"d:\AI in action\K5-L2-Day16-Nhom102")
ANNOTATION_FILE = ROOT / "data" / "annotations" / "instances_val2017.json"
POOL_CSV = ROOT / "data" / "pool_candidates.csv"
DEV_DIR = ROOT / "data" / "images" / "dev"
DEV_CSV = ROOT / "data" / "dev_split.csv"

SEED = 102
N_POS = 5
N_NEG = 5

DEV_DIR.mkdir(parents=True, exist_ok=True)

with open(POOL_CSV, encoding="utf-8") as f:
    pool_ids = {int(r["image_id"]) for r in csv.DictReader(f)}

with open(ANNOTATION_FILE, encoding="utf-8") as f:
    coco = json.load(f)

images = {img["id"]: img for img in coco["images"]}
person_anns = {}
for ann in coco["annotations"]:
    if ann["category_id"] == 1:
        person_anns.setdefault(ann["image_id"], []).append(ann)

pos_candidates = []
neg_candidates = []

for img_id, anns in person_anns.items():
    if img_id in pool_ids:
        continue
    heights = [a["bbox"][3] for a in anns]
    if any(h < 20 and a["area"] < 1024 for a, h in zip(anns, heights)):
        pos_candidates.append(img_id)
    elif all(h >= 25 for h in heights):
        neg_candidates.append(img_id)

rng = random.Random(SEED)
dev_pos = rng.sample(sorted(pos_candidates), N_POS)
dev_neg = rng.sample(sorted(neg_candidates), N_NEG)

dev_rows = []
for label, ids in [(1, dev_pos), (0, dev_neg)]:
    for img_id in ids:
        info = images[img_id]
        fname = info["file_name"]
        url = info.get("coco_url", f"http://images.cocodataset.org/val2017/{fname}")
        dest = DEV_DIR / fname
        if not dest.exists():
            print(f"Tải dev (label={label}): {fname} ...", end=" ", flush=True)
            urllib.request.urlretrieve(url, dest)
            print("OK")
        else:
            print(f"Đã có dev (label={label}): {fname}")
        dev_rows.append({
            "image_id": img_id,
            "file_name": fname,
            "dev_label": label,
            "coco_url": url,
        })

with open(DEV_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["image_id", "file_name", "dev_label", "coco_url"])
    writer.writeheader()
    writer.writerows(dev_rows)

print(f"\n✅ Đã tạo tập dev ({len(dev_rows)} ảnh: {N_POS} dương, {N_NEG} âm) tại {DEV_CSV}")

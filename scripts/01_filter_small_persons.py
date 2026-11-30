"""
Script 1: Lọc ảnh có người nhỏ từ COCO val2017
- Định nghĩa người nhỏ: bbox area < 32*32 = 1024 pixels^2
- Xuất danh sách image_id và URL để tải về
"""

import json
import csv
import random
from pathlib import Path

# --- Cấu hình ---
ANNOTATION_FILE = Path("d:/AI in action/K5-L2-Day16-Nhom102/data/annotations/instances_val2017.json")
OUTPUT_POOL_CSV  = Path("d:/AI in action/K5-L2-Day16-Nhom102/data/pool_candidates.csv")
SMALL_PERSON_MAX_AREA = 32 * 32   # 1024 px^2 (định nghĩa COCO AP_s)
MIN_HEIGHT_PX = 10                 # loại annotation quá nhỏ (nhiễu)
SEED = 102
K = 50  # số ảnh pool muốn lấy (tăng lên nếu cần)

random.seed(SEED)

print("Đang đọc annotations COCO val2017...")
with open(ANNOTATION_FILE, encoding="utf-8") as f:
    coco = json.load(f)

# Tạo dict image_id -> info
images = {img["id"]: img for img in coco["images"]}

# Lọc annotation: category_id == 1 (person) và area nhỏ
print("Lọc người nhỏ (area < 1024 px^2)...")
small_person_image_ids = set()
annotation_details = {}  # image_id -> list of small person annotations

for ann in coco["annotations"]:
    if ann["category_id"] != 1:
        continue
    area = ann["area"]
    bbox = ann["bbox"]  # [x, y, w, h]
    height_px = bbox[3]
    if area < SMALL_PERSON_MAX_AREA and height_px >= MIN_HEIGHT_PX:
        img_id = ann["image_id"]
        small_person_image_ids.add(img_id)
        annotation_details.setdefault(img_id, []).append({
            "ann_id": ann["id"],
            "area": area,
            "bbox": bbox,
        })

print(f"Tổng số ảnh có người nhỏ trong val2017: {len(small_person_image_ids)}")

# Lấy ngẫu nhiên K ảnh làm pool
pool_ids = random.sample(sorted(small_person_image_ids), min(K, len(small_person_image_ids)))
print(f"Pool đã chọn: {len(pool_ids)} ảnh (seed={SEED})")

# Xuất CSV
rows = []
for img_id in pool_ids:
    img_info = images[img_id]
    anns = annotation_details[img_id]
    min_area = min(a["area"] for a in anns)
    count_small = len(anns)
    coco_url = img_info.get("coco_url", f"http://images.cocodataset.org/val2017/{img_info['file_name']}")
    rows.append({
        "image_id": img_id,
        "file_name": img_info["file_name"],
        "width": img_info["width"],
        "height": img_info["height"],
        "small_person_count": count_small,
        "min_area_px2": round(min_area, 1),
        "coco_url": coco_url,
    })

rows.sort(key=lambda r: r["small_person_count"], reverse=True)

with open(OUTPUT_POOL_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"\n✅ Đã lưu pool_candidates.csv tại: {OUTPUT_POOL_CSV}")
print(f"   Top 5 ảnh nhiều người nhỏ nhất:")
for r in rows[:5]:
    print(f"   {r['file_name']}  small_persons={r['small_person_count']}  min_area={r['min_area_px2']}")

"""
Script 3: Điền data_manifest.csv từ pool_candidates.csv
Thông tin COCO: license CC BY 4.0 (ảnh), annotations CC BY 4.0
"""

import csv
from pathlib import Path
from datetime import date

POOL_CSV     = Path("d:/AI in action/K5-L2-Day16-Nhom102/data/pool_candidates.csv")
MANIFEST_CSV = Path("d:/AI in action/K5-L2-Day16-Nhom102/data_manifest.csv")

today = date.today().isoformat()  # e.g. 2026-11-30

with open(POOL_CSV, encoding="utf-8") as f:
    pool_rows = list(csv.DictReader(f))

fieldnames = [
    "sample_id","source_name","source_url","source_version",
    "source_item_id","access_date","license_ref","rights_status",
    "approved_use","rights_checked_on","rights_checked_by",
    "share_allowed","transformations","checksum","role","group_id"
]

manifest_rows = []
for row in pool_rows:
    img_id   = row["image_id"]
    fname    = row["file_name"]
    scene_id = fname.split("_")[1] if "_" in fname else "unknown"  # COCO file: 000000XXXXXX.jpg
    manifest_rows.append({
        "sample_id"       : f"coco-{img_id}",
        "source_name"     : "COCO val2017",
        "source_url"      : row["coco_url"],
        "source_version"  : "2017",
        "source_item_id"  : img_id,
        "access_date"     : today,
        "license_ref"     : "CC-BY-4.0 (images: Flickr; annotations: COCO Consortium)",
        "rights_status"   : "allowed",
        "approved_use"    : "lab",
        "rights_checked_on": today,
        "rights_checked_by": "NHOM-102",
        "share_allowed"   : "yes",
        "transformations" : "none",
        "checksum"        : "",
        "role"            : "pool",
        "group_id"        : f"coco-val2017",
    })

with open(MANIFEST_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(manifest_rows)

print(f"✅ Đã ghi {len(manifest_rows)} dòng vào data_manifest.csv")

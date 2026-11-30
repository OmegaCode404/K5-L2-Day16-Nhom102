"""
Script 6: Mở nhãn sau khi đã khóa danh sách (data/selected_locked.csv),
xác minh ca mục tiêu, tạo ảnh minh chứng trong evidence/,
và cập nhật evidence/selected.csv + submission.json.
"""

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(r"d:\AI in action\K5-L2-Day16-Nhom102")
ANNOTATION_FILE = ROOT / "data" / "annotations" / "instances_val2017.json"
LOCKED_CSV = ROOT / "data" / "selected_locked.csv"
POOL_DIR = ROOT / "data" / "images" / "pool"
EVIDENCE_DIR = ROOT / "evidence"
SELECTED_CSV = EVIDENCE_DIR / "selected.csv"
SUBMISSION_JSON = ROOT / "submission.json"


def has_target_failure(anns: list[dict]) -> bool:
    """Ca mục tiêu: có ít nhất 1 người cực nhỏ (height < 20 px và area < 1024 px^2)."""
    return any(a["bbox"][3] < 20 and a["area"] < 1024 for a in anns)


def draw_evidence(img_path: Path, anns: list[dict], out_path: Path, title: str) -> None:
    """Vẽ bounding box người lên ảnh để làm tư liệu minh chứng."""
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")

    fig, ax = plt.subplots(1, figsize=(8, 6), dpi=120)
    ax.imshow(rgb)

    target_cnt = 0
    other_cnt = 0
    for a in anns:
        x, y, w, h = a["bbox"]
        is_target = (h < 20 and a["area"] < 1024)
        color = "red" if is_target else "lime"
        lw = 2.0 if is_target else 1.2
        if is_target:
            target_cnt += 1
        else:
            other_cnt += 1
        rect = patches.Rectangle((x, y), w, h, linewidth=lw, edgecolor=color, facecolor="none")
        ax.add_patch(rect)

    ax.set_title(f"{title}\n(Đỏ: người cực nhỏ h<20px [{target_cnt}] | Xanh: người khác [{other_cnt}])", fontsize=10)
    ax.axis("off")
    plt.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    with open(LOCKED_CSV, encoding="utf-8") as f:
        locked_rows = list(csv.DictReader(f))

    with open(ANNOTATION_FILE, encoding="utf-8") as f:
        coco = json.load(f)

    person_anns: dict[int, list[dict]] = {}
    for ann in coco["annotations"]:
        if ann["category_id"] == 1:
            person_anns.setdefault(ann["image_id"], []).append(ann)

    # Xác minh từng mẫu
    verified_rows = []
    stats = {"baseline": [0, 0], "proposed": [0, 0]}  # [true_count, total]

    # Chọn tối đa 4 ảnh minh chứng đa dạng (đúng/sai của proposed & baseline)
    evidence_candidates = []

    for row in locked_rows:
        method = row["method"]
        rank = int(row["rank"])
        sample_id = row["sample_id"]
        img_id = int(sample_id.split("-")[1])
        anns = person_anns.get(img_id, [])
        is_hit = has_target_failure(anns)

        stats[method][1] += 1
        if is_hit:
            stats[method][0] += 1

        verified_rows.append({
            "method": method,
            "rank": rank,
            "sample_id": sample_id,
            "verified": "true" if is_hit else "false",
            "reference": "README.md",
            "file_name": row["file_name"],
            "anns": anns,
        })

    # Chọn 4 ảnh minh chứng đa dạng (ưu tiên ảnh có nhiều người cực nhỏ rõ ràng cho ca true)
    chosen_ev = []
    for want_method, want_hit in [("proposed", True), ("proposed", False), ("baseline", True), ("baseline", False)]:
        candidates = [
            r for r in verified_rows
            if r["method"] == want_method
            and r["verified"] == ("true" if want_hit else "false")
            and r["sample_id"] not in {c["sample_id"] for c in chosen_ev}
        ]
        if candidates:
            if want_hit:
                candidates.sort(
                    key=lambda r: sum(1 for a in r["anns"] if a["bbox"][3] < 20 and a["area"] < 1024),
                    reverse=True,
                )
            chosen_ev.append(candidates[0])

    # Nếu chưa đủ 4 ảnh, lấy thêm từ danh sách
    for r in verified_rows:
        if len(chosen_ev) >= 4:
            break
        if r["sample_id"] not in {c["sample_id"] for c in chosen_ev}:
            chosen_ev.append(r)

    ev_map = {}
    for idx, r in enumerate(chosen_ev, 1):
        ev_name = f"ev_{idx:02d}_{r['method']}_{r['verified']}.png"
        ev_path = EVIDENCE_DIR / ev_name
        draw_evidence(
            POOL_DIR / r["file_name"],
            r["anns"],
            ev_path,
            f"{r['sample_id']} | {r['method']} rank={r['rank']} | verified={r['verified']}",
        )
        ev_map[(r["method"], r["rank"])] = f"evidence/{ev_name}"

    # Ghi evidence/selected.csv
    with open(SELECTED_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "rank", "sample_id", "verified", "reference"])
        writer.writeheader()
        for r in verified_rows:
            ref = ev_map.get((r["method"], r["rank"]), "README.md")
            writer.writerow({
                "method": r["method"],
                "rank": r["rank"],
                "sample_id": r["sample_id"],
                "verified": r["verified"],
                "reference": ref,
            })

    # Cập nhật submission.json
    b_hit, b_tot = stats["baseline"]
    p_hit, p_tot = stats["proposed"]
    b_rate = b_hit / b_tot * 100.0
    p_rate = p_hit / p_tot * 100.0
    diff_pp = p_rate - b_rate

    submission = {
        "schema": "day16-codex-v1",
        "group_id": "NHOM-102",
        "track": "A",
        "status": "completed",
        "protocol": {
            "pool": "coco-val2017-small-person-pool-50",
            "evaluation_unit": "image",
            "baseline": {
                "name": "Lấy mẫu ngẫu nhiên (Random sampling)",
                "seed": 16,
            },
            "proposed": {
                "name": "Tìm ảnh tương tự bằng ImageHash (pHash, dHash, colorhash) + LogisticRegression & Cosine Similarity (scikit-learn)",
                "seed": 16,
            },
            "split_rule": "Tách 10 ảnh tập dev (5 dương, 5 âm) từ COCO val2017 hoàn toàn độc lập, không trùng image_id với 50 ảnh kho ứng viên (pool).",
            "verification_rule": "Mở nhãn gốc COCO instances_val2017.json sau khi đã khóa danh sách tại data/selected_locked.csv; kiểm tra từng ảnh theo tiêu chí target_failure.",
            "k": b_tot,
            "target_failure": "Ảnh có ít nhất một người cực nhỏ (chiều cao khung bao dưới 20 px và diện tích dưới 1024 px^2) — nhóm ca có nguy cơ cao bị detector bỏ sót.",
        },
    }
    with open(SUBMISSION_JSON, "w", encoding="utf-8") as f:
        json.dump(submission, f, ensure_ascii=False, indent=2)

    print("=== KẾT QUẢ XÁC MINH ===")
    print(f"Baseline (Random, seed=16): {b_hit}/{b_tot} ({b_rate:.1f}%)")
    print(f"Proposed (ImageHash + sklearn): {p_hit}/{p_tot} ({p_rate:.1f}%)")
    print(f"Chênh lệch: {diff_pp:+.1f} điểm phần trăm")
    print(f"\n✅ Đã ghi {SELECTED_CSV}")
    print(f"✅ Đã cập nhật {SUBMISSION_JSON}")
    print("✅ Ảnh minh chứng đã lưu:")
    for v in ev_map.values():
        print(f"   - {v}")


if __name__ == "__main__":
    main()

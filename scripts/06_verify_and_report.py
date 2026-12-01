"""
Script 6: Mở nhãn sau khi đã khóa danh sách (data/selected_locked.csv),
xác minh ca mục tiêu, tạo ảnh minh chứng trong evidence/,
và cập nhật evidence/selected.csv + submission.json.
"""

import csv
import json
import argparse
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt
from PIL import Image
from detector_verification import (
    CONFIDENCE, MATCH_IOU, NMS_IOU, IMAGE_SIZE,
    is_small_person, predict_people, verify_people,
)

ROOT = Path(__file__).resolve().parents[1]
ANNOTATION_FILE = ROOT / "data" / "annotations" / "instances_val2017.json"
LOCKED_CSV = ROOT / "data" / "selected_locked.csv"
POOL_DIR = ROOT / "data" / "images" / "pool"
EVIDENCE_DIR = ROOT / "evidence"
SELECTED_CSV = EVIDENCE_DIR / "selected.csv"
SUBMISSION_JSON = ROOT / "submission.json"


def has_target_failure(anns: list[dict], predictions: list[dict]) -> bool:
    """Dương tính khi có GT người nhỏ không ghép được dự đoán detector."""
    return verify_people(anns, predictions)["verified"]


def draw_evidence(img_path, anns, predictions, verification, out_path, title, source):
    """Vẽ GT người nhỏ, dự đoán detector và tối đa ba vùng phóng to."""
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")

    targets = [a for a in anns if is_small_person(a)]
    fig = plt.figure(figsize=(11, 9 if targets else 7), dpi=140)
    grid = (fig.add_gridspec(2, 3, height_ratios=[4, 1.4])
            if targets else fig.add_gridspec(1, 3))
    ax = fig.add_subplot(grid[0, :])
    ax.imshow(rgb)

    missed = set(verification["missed_ids"])
    for prediction in predictions:
        x1, y1, x2, y2 = prediction["xyxy"]
        ax.add_patch(patches.Rectangle((x1, y1), x2-x1, y2-y1,
                     linewidth=1, edgecolor="dodgerblue", facecolor="none"))
    for a in targets:
        x, y, w, h = a["bbox"]
        color = "red" if a["id"] in missed else "limegreen"
        rect = patches.Rectangle((x, y), w, h, linewidth=2, edgecolor=color, facecolor="none")
        ax.add_patch(rect)

    ax.set_title(f"{title}\nNgười nhỏ: {len(targets)} | Bị bỏ sót: {len(missed)}", fontsize=11)
    ax.axis("off")
    targets.sort(key=lambda a: (a["id"] not in missed, a["id"]))
    for index in range(3 if targets else 0):
        crop_ax = fig.add_subplot(grid[1, index])
        crop_ax.axis("off")
        if index >= len(targets):
            continue
        annotation = targets[index]
        x, y, w, h = annotation["bbox"]
        left, top = max(0, x-16), max(0, y-16)
        right, bottom = min(rgb.width, x+w+16), min(rgb.height, y+h+16)
        crop_ax.imshow(rgb)
        crop_ax.set_xlim(left, right)
        crop_ax.set_ylim(bottom, top)
        for prediction in predictions:
            x1, y1, x2, y2 = prediction["xyxy"]
            crop_ax.add_patch(patches.Rectangle((x1, y1), x2-x1, y2-y1,
                              linewidth=1, edgecolor="dodgerblue", facecolor="none"))
        color = "red" if annotation["id"] in missed else "limegreen"
        crop_ax.add_patch(patches.Rectangle((x, y), w, h, linewidth=2,
                          edgecolor=color, facecolor="none"))
        crop_ax.set_title(f"GT {annotation['id']} | h={h:.1f}px", fontsize=9)
    fig.text(0.5, 0.065, "Đỏ: GT nhỏ bị bỏ sót | Xanh lá: GT nhỏ đã ghép | Xanh dương: dự đoán person", ha="center", fontsize=9)
    fig.text(0.5, 0.04, f"YOLOv8n | conf={CONFIDENCE} | IoU ghép={MATCH_IOU} | NMS IoU={NMS_IOU}", ha="center", fontsize=9)
    fig.text(0.5, 0.015, source, ha="center", fontsize=7)
    fig.subplots_adjust(bottom=0.12, top=0.93, hspace=0.28)
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def main(output_dir=None) -> None:
    from ultralytics import YOLO

    evidence_dir = Path(output_dir) if output_dir else EVIDENCE_DIR
    evidence_dir.mkdir(parents=True, exist_ok=True)
    selected_csv = evidence_dir / "selected.csv"
    submission_json = evidence_dir / "submission.json" if output_dir else SUBMISSION_JSON
    locked_sha = hashlib.sha256(LOCKED_CSV.read_bytes()).hexdigest()
    with open(LOCKED_CSV, encoding="utf-8") as f:
        locked_rows = list(csv.DictReader(f))

    for method in ["baseline", "proposed"]:
        rows = [r for r in locked_rows if r["method"] == method]
        if len(rows) != 10 or len({r["sample_id"] for r in rows}) != 10 or sorted(int(r["rank"]) for r in rows) != list(range(1, 11)):
            raise ValueError(f"Danh sách khóa không hợp lệ: {method}")
    weights = ROOT / "models" / "yolov8n.pt"
    weights.parent.mkdir(exist_ok=True)
    model = YOLO(str(weights))
    predictions = {}
    # Inference trên ảnh đã chọn trước khi đọc GT; không thay lựa chọn hoặc thứ hạng.
    for row in locked_rows:
        if row["sample_id"] not in predictions:
            predictions[row["sample_id"]] = predict_people(model, POOL_DIR / row["file_name"])
    (evidence_dir / "detector_predictions.json").write_text(
        json.dumps(predictions, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")

    with open(ANNOTATION_FILE, encoding="utf-8") as f:
        coco = json.load(f)

    person_anns: dict[int, list[dict]] = {}
    images = {image["id"]: image for image in coco["images"]}
    licenses = {license["id"]: license for license in coco["licenses"]}
    for ann in coco["annotations"]:
        if ann["category_id"] == 1:
            person_anns.setdefault(ann["image_id"], []).append(ann)

    # Xác minh từng mẫu
    verified_rows = []
    stats = {"baseline": [0, 0], "proposed": [0, 0]}  # [true_count, total]

    for row in locked_rows:
        method = row["method"]
        rank = int(row["rank"])
        sample_id = row["sample_id"]
        img_id = int(sample_id.split("-")[1])
        anns = person_anns.get(img_id, [])
        verification = verify_people(anns, predictions[sample_id])
        is_hit = verification["verified"]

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
            "verification": verification,
            "license_id": images[img_id]["license"],
        })

    # Chọn 4 ảnh minh chứng đa dạng (ưu tiên ảnh có nhiều người cực nhỏ rõ ràng cho ca true)
    chosen_ev = []
    for want_method, want_hit in [("proposed", True), ("proposed", False), ("baseline", True), ("baseline", False)]:
        candidates = [
            r for r in verified_rows
            if r["method"] == want_method
            and r["verified"] == ("true" if want_hit else "false")
            and r["sample_id"] not in {c["sample_id"] for c in chosen_ev}
            and r["license_id"] in {1, 2, 4, 5}
        ]
        if candidates:
            if want_hit:
                candidates.sort(
                    key=lambda r: len(r["verification"]["missed_ids"]),
                    reverse=True,
                )
            chosen_ev.append(candidates[0])

    # Nếu chưa đủ 4 ảnh, lấy thêm từ danh sách
    for r in verified_rows:
        if len(chosen_ev) >= 4:
            break
        if r["sample_id"] not in {c["sample_id"] for c in chosen_ev} and r["license_id"] in {1, 2, 4, 5}:
            chosen_ev.append(r)

    if len(chosen_ev) != 4:
        raise ValueError("Chưa đủ 4 ảnh minh chứng có giấy phép cho phép tạo phái sinh.")

    ev_map = {}
    for idx, r in enumerate(chosen_ev, 1):
        ev_name = f"ev_{idx:02d}_{r['method']}_{r['verified']}.png"
        ev_path = evidence_dir / ev_name
        info = images[int(r["sample_id"].split("-")[1])]
        source = f"COCO {info['id']} | {info['flickr_url']} | {licenses[r['license_id']]['url']}"
        draw_evidence(
            POOL_DIR / r["file_name"],
            r["anns"],
            predictions[r["sample_id"]],
            r["verification"],
            ev_path,
            f"{r['sample_id']} | {r['method']} rank={r['rank']} | verified={r['verified']}",
            source,
        )
        ev_map[(r["method"], r["rank"])] = f"evidence/{ev_name}"

    # Ghi evidence/selected.csv
    with open(selected_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "rank", "sample_id", "verified", "reference"], lineterminator="\n")
        writer.writeheader()
        for r in verified_rows:
            ref = ev_map.get((r["method"], r["rank"]), "evidence/detector_verification.json")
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
        "status": "partial",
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
            "split_rule": "Dev 10 ảnh (5 dương, 5 âm theo kích thước) không trùng image_id với 50 ảnh pool; chưa xác minh độc lập theo cảnh/chuyến. Pool đã lọc bằng nhãn người nhỏ, hậu kiểm hồi cứu trên danh sách đã khóa.",
            "verification_rule": "YOLOv8n pretrained COCO, class person=0, confidence>=0.30, imgsz=640, rect=False, FP32 CPU, NMS IoU=0.70. Ghép một-một dự đoán theo confidence giảm dần với GT person không crowd tại IoU>=0.50. Hậu kiểm hồi cứu trên danh sách đã khóa; xem detector_verification.json và detector_predictions.json.",
            "k": b_tot,
            "target_failure": "Ảnh có ít nhất một GT person không crowd, 0 < bbox height < 20 px và 0 < COCO annotation area < 1024 px^2, không ghép được dự đoán person ở confidence>=0.30 và IoU>=0.50.",
        },
    }
    with open(submission_json, "w", encoding="utf-8", newline="\n") as f:
        json.dump(submission, f, ensure_ascii=False, indent=2)

    if hashlib.sha256(LOCKED_CSV.read_bytes()).hexdigest() != locked_sha:
        raise RuntimeError("Danh sách khóa đã thay đổi trong khi chạy.")
    summary = dict(model="yolov8n.pt", model_sha256=hashlib.sha256(weights.read_bytes()).hexdigest(),
        locked_sha256=locked_sha, conf=CONFIDENCE, match_iou=MATCH_IOU,
        nms_iou=NMS_IOU, imgsz=IMAGE_SIZE, device="cpu",
        created_utc=datetime.now(timezone.utc).isoformat(), stats=stats,
        difference_pp=round(diff_pp, 6),
        images={r["sample_id"]: r["verification"] for r in verified_rows},
        examples=[dict(sample_id=r["sample_id"], method=r["method"], rank=r["rank"],
                       license_id=r["license_id"],
                       reference=ev_map[(r["method"], r["rank"])]) for r in chosen_ev])
    (evidence_dir / "detector_verification.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")

    print("=== KẾT QUẢ XÁC MINH ===")
    print(f"Baseline (Random, seed=16): {b_hit}/{b_tot} ({b_rate:.1f}%)")
    print(f"Proposed (ImageHash + sklearn): {p_hit}/{p_tot} ({p_rate:.1f}%)")
    print(f"Chênh lệch: {diff_pp:+.1f} điểm phần trăm")
    print(f"\n✅ Đã ghi {selected_csv}")
    print(f"✅ Đã cập nhật {submission_json}")
    print("✅ Ảnh minh chứng đã lưu:")
    for v in ev_map.values():
        print(f"   - {v}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, help="Ghi toàn bộ kết quả thử vào thư mục riêng.")
    main(parser.parse_args().output_dir)

"""
Script 5: Chạy 2 phương pháp trên 50 ảnh pool (KHÔNG đọc nhãn pool).
- baseline: Chọn ngẫu nhiên K=10 ảnh (seed=16).
- proposed: Trích xuất đặc trưng ImageHash (pHash, dHash, colorhash) + thống kê ảnh (PIL/NumPy),
            huấn luyện LogisticRegression (scikit-learn) trên tập dev (10 ảnh) và xếp hạng 50 ảnh pool.
- Khóa danh sách top K=10 của mỗi cách vào data/selected_locked.csv trước khi mở nhãn.
"""

import csv
import random
from pathlib import Path

import imagehash
import numpy as np
from PIL import Image
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(r"d:\AI in action\K5-L2-Day16-Nhom102")
DEV_CSV = ROOT / "data" / "dev_split.csv"
DEV_DIR = ROOT / "data" / "images" / "dev"
POOL_CSV = ROOT / "data" / "pool_candidates.csv"
POOL_DIR = ROOT / "data" / "images" / "pool"
LOCKED_CSV = ROOT / "data" / "selected_locked.csv"

K = 10
BASELINE_SEED = 16


def extract_features(img_path: Path) -> np.ndarray:
    """Trích xuất vector đặc trưng từ ImageHash + thống kê ảnh (không dùng nhãn)."""
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size

        # 1. ImageHash bit vectors (64 + 64 + 42 = 170 dims)
        p_bits = imagehash.phash(rgb).hash.flatten().astype(np.float32)
        d_bits = imagehash.dhash(rgb).hash.flatten().astype(np.float32)
        c_bits = imagehash.colorhash(rgb).hash.flatten().astype(np.float32)

        # 2. Thống kê không gian & mật độ cạnh trên ảnh resize cố định (256x256)
        gray = np.asarray(rgb.convert("L").resize((256, 256)), dtype=np.float32) / 255.0
        gx = np.abs(np.diff(gray, axis=1))
        gy = np.abs(np.diff(gray, axis=0))
        edge_mean = float(0.5 * (gx.mean() + gy.mean()))
        edge_std = float(0.5 * (gx.std() + gy.std()))
        high_freq_ratio = float((gx > 0.08).mean())

        # Chia lưới 4x4 để nắm phân bố chi tiết nhỏ theo vùng
        grid_feats = []
        for r in range(4):
            for c in range(4):
                patch = gray[r * 64 : (r + 1) * 64, c * 64 : (c + 1) * 64]
                px = np.abs(np.diff(patch, axis=1))
                grid_feats.append(float(px.mean()))
                grid_feats.append(float(patch.std()))

        # 3. Thống kê màu RGB & kích thước gốc
        arr = np.asarray(rgb.resize((256, 256)), dtype=np.float32) / 255.0
        rgb_mean = arr.mean(axis=(0, 1))
        rgb_std = arr.std(axis=(0, 1))
        meta_feats = np.array(
            [w / 1000.0, h / 1000.0, w / max(h, 1), edge_mean, edge_std, high_freq_ratio],
            dtype=np.float32,
        )

    return np.concatenate([p_bits, d_bits, c_bits, meta_feats, rgb_mean, rgb_std, np.array(grid_feats, dtype=np.float32)])


def main() -> None:
    # Đọc danh sách dev
    with open(DEV_CSV, encoding="utf-8") as f:
        dev_rows = list(csv.DictReader(f))

    X_dev = np.vstack([extract_features(DEV_DIR / r["file_name"]) for r in dev_rows])
    y_dev = np.array([int(r["dev_label"]) for r in dev_rows])

    # Đọc danh sách pool (chỉ lấy image_id và file_name, KHÔNG đọc thông số nhãn)
    with open(POOL_CSV, encoding="utf-8") as f:
        pool_rows = [
            {"image_id": r["image_id"], "file_name": r["file_name"], "sample_id": f"coco-{r['image_id']}"}
            for r in csv.DictReader(f)
        ]

    # Sắp xếp cố định theo sample_id để baseline có thể tái lập hoàn toàn
    pool_rows.sort(key=lambda r: r["sample_id"])
    X_pool = np.vstack([extract_features(POOL_DIR / r["file_name"]) for r in pool_rows])

    # --- Phương pháp 1: Baseline (Random Sampling) ---
    rng = random.Random(BASELINE_SEED)
    baseline_selected = rng.sample(pool_rows, K)

    # --- Phương pháp 2: Proposed (ImageHash + scikit-learn) ---
    clf = make_pipeline(
        StandardScaler(),
        LogisticRegression(C=0.2, max_iter=1000, random_state=BASELINE_SEED),
    )
    clf.fit(X_dev, y_dev)
    prob_pos = clf.predict_proba(X_pool)[:, 1]

    # Kết hợp thêm cosine similarity với tâm cụm dương tính trong dev (sau chuẩn hóa)
    scaler = clf.named_steps["standardscaler"]
    X_dev_pos_scaled = scaler.transform(X_dev[y_dev == 1])
    X_pool_scaled = scaler.transform(X_pool)
    sim_to_pos = cosine_similarity(X_pool_scaled, X_dev_pos_scaled).mean(axis=1)

    scores = 0.7 * prob_pos + 0.3 * ((sim_to_pos + 1.0) / 2.0)

    ranked_indices = np.argsort(-scores)
    proposed_selected = [pool_rows[i] for i in ranked_indices[:K]]

    # Ghi file khóa danh sách (chưa mở nhãn)
    locked_rows = []
    for rank, row in enumerate(baseline_selected, 1):
        locked_rows.append({
            "method": "baseline",
            "rank": rank,
            "sample_id": row["sample_id"],
            "file_name": row["file_name"],
            "score": "",
        })
    for rank, idx in enumerate(ranked_indices[:K], 1):
        row = pool_rows[idx]
        locked_rows.append({
            "method": "proposed",
            "rank": rank,
            "sample_id": row["sample_id"],
            "file_name": row["file_name"],
            "score": f"{scores[idx]:.4f}",
        })

    with open(LOCKED_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["method", "rank", "sample_id", "file_name", "score"])
        writer.writeheader()
        writer.writerows(locked_rows)

    print(f"✅ Đã khóa danh sách {K} ảnh baseline + {K} ảnh proposed tại: {LOCKED_CSV}")
    print("\nTop 5 baseline:", [r["sample_id"] for r in baseline_selected[:5]])
    print("Top 5 proposed:", [r["sample_id"] for r in proposed_selected[:5]])


if __name__ == "__main__":
    main()

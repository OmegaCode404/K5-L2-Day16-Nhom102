# Day 16 · Đề A · Tìm thêm ảnh có người nhỏ bị bỏ sót

Tìm thêm ảnh chứa người nhỏ mà mô hình đã bỏ sót. So sánh cách tìm của nhóm với chọn ngẫu nhiên. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề A. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Trong `protocol.target_failure`, định nghĩa người nhỏ và thế nào là một ca bỏ sót. Nếu dùng mô hình phát hiện, ghi phiên bản, ngưỡng tin cậy và ngưỡng IoU (độ chồng giữa hai khung bao) dùng để xác minh.
- Chọn cùng `K` ảnh từ cùng kho ứng viên cho hai cách. Dùng chọn ngẫu nhiên làm đối chứng. Tách tập dùng để phát triển phương pháp khỏi kho ứng viên. Nếu giả lập kho chưa gán nhãn, chỉ mở nhãn sau khi đã chốt danh sách.
- Điền `evidence/selected.csv`. Đặt `method=baseline` cho chọn ngẫu nhiên và `method=proposed` cho cách của nhóm. Đánh `rank` từ 1 đến `K` riêng cho mỗi cách. `verified=true` khi ảnh có lỗi mục tiêu đã xác minh, `false` khi đã kiểm và ảnh không có lỗi đó.
- Báo tỷ lệ ảnh có lỗi mục tiêu cho từng cách và mức chênh theo điểm phần trăm. Nếu đối chứng bằng 0, chỉ báo chênh lệch. Minh họa ít nhất **3 ảnh** đúng hoặc sai bằng tư liệu được phép chia sẻ.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "A",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Lấy mẫu ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Tìm ảnh tương tự",
      "seed": null
    },
    "split_rule": "Tách tập dev khỏi kho ứng viên theo cảnh.",
    "verification_rule": "Đối chiếu nhãn gốc và dự đoán sau khi khóa danh sách. Ngưỡng tin cậy 0,30 và IoU 0,50.",
    "k": 2,
    "target_failure": "Ảnh có ít nhất một người cao dưới 32 px mà detector bỏ sót."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,img-02,false,README.md
baseline,2,img-03,false,README.md
proposed,1,img-01,true,README.md
proposed,2,img-02,false,README.md
```

Kết quả ví dụ: đối chứng 0/2, cách của nhóm 1/2, chênh lệch **+50 điểm phần trăm**.

## Khung báo cáo nộp bài

### Vấn đề và nghiên cứu

- **Phạm vi & mục tiêu:** Tìm thêm các ảnh chứa **người cực nhỏ** (chiều cao khung bao $h < 20\text{ px}$ và diện tích $< 1024\text{ px}^2$) trong kho ảnh ứng viên `pool` gồm 50 ảnh trích từ COCO `val2017` — đây là nhóm ca đối tượng nhỏ có nguy cơ bị các mô hình phát hiện người (object detector) bỏ sót cao nhất.
- **Giả thuyết:** Các ảnh có cùng kiểu bối cảnh rộng, đông người hoặc mật độ chi tiết cao vùng nền (ví dụ: sự kiện ngoài trời, sân bãi, đám đông ở xa) có đặc trưng perceptual hash và phân bố mật độ cạnh/lưới không gian tương đồng nhau. Do đó, có thể dùng một mô hình học máy nhẹ (`ImageHash` + `scikit-learn`) huấn luyện trên tập mẫu nhỏ `dev` (10 ảnh) để xếp hạng và tìm ra các ảnh chứa người cực nhỏ tốt hơn chọn ngẫu nhiên, mà không cần đọc nhãn của `pool`.
- **Tài liệu kỹ thuật tham khảo:**
  - Tsung-Yi Lin et al. (2014), *Microsoft COCO: Common Objects in Context* (ECCV 2014) — định nghĩa thang đo đối tượng nhỏ $AP_s$ với diện tích $\text{area} < 32^2 = 1024\text{ px}^2$.
  - Buchner, J. (2013–2023), *ImageHash: Perceptual Image Hashing in Python* (`pHash`, `dHash`, `colorhash`) kết hợp phân loại tuyến tính chuẩn hóa (`StandardScaler` + `LogisticRegression` trong `scikit-learn`).
- **Lý do chọn phương pháp:** Phù hợp với điều kiện không sử dụng nhãn của kho `pool`, chạy nhanh hoàn toàn trên CPU với thư viện nhẹ (`ImageHash`, `scikit-learn`, `Pillow`, `NumPy`), dễ tái lập với seed cố định.

### Dữ liệu và quyền sử dụng

- **Nguồn dữ liệu:** Bộ dữ liệu **MS COCO 2017 (`val2017`)** tại [cocodataset.org](https://cocodataset.org) (file `instances_val2017.json` và ảnh JPEG tương ứng).
- **Lý do chọn dữ liệu:** COCO `val2017` có nhãn bounding box chuẩn cho lớp `person` (`category_id = 1`) với thông số kích thước `bbox` và `area` chính xác đến từng pixel, giúp định nghĩa và xác minh khách quan người nhỏ/cực nhỏ sau khi khóa danh sách.
- **Cách chia tập & quy mô:**
  - Từ 5.000 ảnh của COCO `val2017`, lọc ra **994 ảnh** có ít nhất một người nhỏ ($\text{area} < 1024\text{ px}^2$, chiều cao $h \ge 10\text{ px}$).
  - **`pool` (50 ảnh):** Lấy mẫu ngẫu nhiên với `seed = 102` (file [data/pool_candidates.csv](data/pool_candidates.csv)), lưu tại `data/images/pool/` và kê khai đầy đủ 50 dòng với `role=pool` trong [data_manifest.csv](data_manifest.csv).
  - **`dev` (10 ảnh):** Tách hoàn toàn độc lập từ các ảnh còn lại trong `val2017` (**không trùng `image_id` với `pool`**), gồm 5 ảnh dương tính (có người cực nhỏ $h < 20\text{ px}$) và 5 ảnh âm tính (chỉ có người $h \ge 25\text{ px}$), lưu tại [data/dev_split.csv](data/dev_split.csv) và `data/images/dev/`.
- **Giới hạn dữ liệu:** Toàn bộ 50 ảnh trong `pool` đều đã có ít nhất 1 người nhỏ ($\text{area} < 1024\text{ px}^2$), trong đó 21/50 ảnh (42,0%) đạt tiêu chí người cực nhỏ ($h < 20\text{ px}$). Số lượng mẫu `dev` còn nhỏ (10 ảnh).
- **Quyền sử dụng:** Ảnh gốc COCO có nguồn từ Flickr và nhãn từ COCO Consortium theo giấy phép **CC BY 4.0** (`rights_status=allowed`, `approved_use=lab`, `share_allowed=yes`), đã kiểm quyền ngày `2026-11-30` bởi `NHOM-102`.

### Cài đặt và chạy lại

- **Môi trường & phiên bản thư viện:**
  - Python `3.15.2`
  - `ImageHash==4.3.2`, `scikit-learn==1.9.1`, `numpy==2.5.5`, `pandas==3.1.1`, `pillow==13.0.0`, `matplotlib==3.11.2`, `scipy==1.18.1`
- **Thứ tự các script chạy lại toàn bộ quy trình:**
  1. `scripts/01_filter_small_persons.py` — lọc 994 ảnh có người nhỏ và chọn 50 ảnh `pool` (`seed=102`).
  2. `scripts/02_download_pool_images.py` — tải 50 ảnh `pool` về `data/images/pool/`.
  3. `scripts/03_fill_manifest.py` — điền 50 dòng vào `data_manifest.csv`.
  4. `scripts/04_prepare_dev_split.py` — tách và tải 10 ảnh `dev` độc lập (`seed=102`).
  5. `scripts/05_run_methods.py` — chạy `baseline` (`seed=16`) và `proposed` (`ImageHash` + `LogisticRegression(C=0.2, random_state=16)` + `cosine_similarity` theo tỷ trọng `0.7 * prob + 0.3 * sim_norm`), khóa top $K=10$ ảnh vào `data/selected_locked.csv` trước khi mở nhãn.
  6. `scripts/06_verify_and_report.py` — mở `data/annotations/instances_val2017.json`, xác minh từng ảnh và xuất `evidence/selected.csv`, `submission.json` cùng 4 ảnh minh chứng.
- **Lệnh demo chạy lại nhanh (từ bước chọn mẫu và xác minh):**
  ```powershell
  .\.venv\Scripts\python.exe scripts\05_run_methods.py
  .\.venv\Scripts\python.exe scripts\06_verify_and_report.py
  ```

### Đối chứng và kết quả

- **Đơn vị đánh giá:** `image` ($K = 10$ ảnh mỗi phương pháp trên cùng kho ứng viên 50 ảnh `pool`).
- **Điều kiện so sánh:** Cả `baseline` (chọn ngẫu nhiên với `seed=16`) và `proposed` đều không đọc nhãn `pool`; chỉ mở nhãn `instances_val2017.json` sau khi đã khóa danh sách tại [data/selected_locked.csv](data/selected_locked.csv).
- **Bảng kết quả xác minh** (chi tiết từng ảnh tại [evidence/selected.csv](evidence/selected.csv)):

| Phương pháp | Cấu hình | Số ca đạt tiêu chí / Tổng ($K$) | Tỷ lệ |
| --- | --- | --- | --- |
| `baseline` | Lấy mẫu ngẫu nhiên (`seed=16`) | `6 / 10` | `60,0%` |
| `proposed` | `ImageHash` + `LogisticRegression` & `Cosine Similarity` | `5 / 10` | `50,0%` |
| **Chênh lệch (`proposed - baseline`)** | — | **-1 ảnh** | **-10,0 điểm phần trăm** |

- **Minh chứng hình ảnh trực quan** (khung đỏ: người cực nhỏ $h < 20\text{ px}$; khung xanh: người khác):
  - [evidence/ev_01_proposed_true.png](evidence/ev_01_proposed_true.png) — `coco-338219` (`proposed`, `rank=1`, `verified=true`): có 4 người cực nhỏ $h < 20\text{ px}$ đứng ở hậu cảnh phía sau dàn xe máy.
  - [evidence/ev_02_proposed_false.png](evidence/ev_02_proposed_false.png) — `coco-520659` (`proposed`, `rank=3`, `verified=false`): có 14 người nhưng đều $h \ge 20\text{ px}$ (0 người cực nhỏ).
  - [evidence/ev_03_baseline_true.png](evidence/ev_03_baseline_true.png) — `coco-308587` (`baseline`, `rank=4`, `verified=true`): có 13 người cực nhỏ $h < 20\text{ px}$ đang lướt ván diều trên biển và đi bộ dọc bãi biển ở xa.
  - [evidence/ev_04_baseline_false.png](evidence/ev_04_baseline_false.png) — `coco-84270` (`baseline`, `rank=3`, `verified=false`): cảnh sảnh sân bay có 14 người nhưng đều ở cự ly gần/trung bình ($h \ge 20\text{ px}$).

### Phân tích lỗi và bước tiếp theo

- **Phân tích ca sai (`coco-520659` — [evidence/ev_02_proposed_false.png](evidence/ev_02_proposed_false.png)):** Phương pháp `proposed` xếp `coco-520659` ở `rank=3` nhưng thực tế ảnh này không có người cực nhỏ ($0$ người có $h < 20\text{ px}$). Nguyên nhân là các đặc trưng `ImageHash` (`pHash`, `dHash`, `colorhash`) và mật độ cạnh trên lưới 4×4 nắm bắt **bố cục tổng thể** và **nhiễu nền tần số cao** (bạt lều bãi biển, chữ in lớn, ván lướt sóng xếp dày, tán cây) thay vì phân biệt được kích thước thực của từng cá thể người nhỏ. Bên cạnh đó, tập `dev` chỉ có 10 ảnh nên bộ phân loại tuyến tính dễ khớp theo màu sắc/kết cấu nền của 5 ảnh mẫu dương tính.
- **Bước tiếp theo để cải thiện:**
  1. Mở rộng tập `dev` (từ 10 lên 50–100 ảnh) và trích xuất đặc trưng đa tỷ lệ (multi-scale patch/HOG hoặc embedding cục bộ) thay vì hash toàn ảnh.
  2. Tích hợp trực tiếp mô hình detector (ví dụ YOLOv8/Faster R-CNN) để lấy các vùng đề xuất có điểm tin cậy thấp ($0{,}10 \le \text{conf} < 0{,}30$) làm tín hiệu tìm ca bỏ sót thật thay cho chỉ dựa vào đặc trưng ảnh thô.

### Demo và đóng góp

- **Phân công đóng góp (Nhóm 102):**
  - `Vũ Minh Châu - 2A202603102`: Thu thập dữ liệu COCO `val2017`, lọc kho `pool` 50 ảnh, tách 10 ảnh `dev` độc lập và kiểm tra bản quyền trong `data_manifest.csv`.
  - `Vũ Minh Châu - 2A202603102`: Xây dựng pipeline trích xuất đặc trưng `ImageHash` + mô hình `scikit-learn` (`05_run_methods.py`) và khóa danh sách chọn mẫu.
  - `Nguyễn Mạnh Dũng - 2A202603197`: Viết script xác minh hậu kiểm (`06_verify_and_report.py`), vẽ 4 ảnh minh chứng trong `evidence/`, tổng hợp bảng đối chứng và hoàn thiện báo cáo.
- **Bước đã demo và giải thích ca sai:** Đã chạy demo trực tiếp lệnh `05_run_methods.py` và `06_verify_and_report.py` trên 50 ảnh `pool` (cho kết quả `baseline 6/10`, `proposed 5/10`), đồng thời đối chiếu ảnh minh chứng [evidence/ev_02_proposed_false.png](evidence/ev_02_proposed_false.png) để giải thích hiện tượng phương pháp dựa trên `ImageHash` bị đánh lừa bởi nền có nhiều chi tiết cạnh cao (ván lướt sóng và tán cây) dù không có người cao dưới 20 px.


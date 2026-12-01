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

- **Phạm vi & mục tiêu:** Tìm ảnh có **người cực nhỏ thực sự bị YOLOv8n bỏ sót** trong kho ứng viên `pool` gồm 50 ảnh COCO `val2017`. Ca mục tiêu là GT `person` không phải crowd, có chiều cao bbox $0 < h < 20\text{ px}$ và COCO annotation area $0 < area < 1024\text{ px}^2$, không ghép được với dự đoán person tại confidence ≥ 0,30 và IoU ≥ 0,50. `area` lấy từ annotation COCO, không mặc định bằng diện tích hình chữ nhật bbox.
- **Giả thuyết:** Các ảnh có cùng kiểu bối cảnh rộng, đông người hoặc mật độ chi tiết cao vùng nền (ví dụ: sự kiện ngoài trời, sân bãi, đám đông ở xa) có đặc trưng perceptual hash và phân bố mật độ cạnh/lưới không gian tương đồng nhau. Do đó, có thể dùng một mô hình học máy nhẹ (`ImageHash` + `scikit-learn`) huấn luyện trên tập mẫu nhỏ `dev` (10 ảnh) để xếp hạng và tìm ra các ảnh chứa người cực nhỏ tốt hơn chọn ngẫu nhiên, mà không cần đọc nhãn của `pool`.
- **Tài liệu kỹ thuật tham khảo:**
  - Tsung-Yi Lin et al. (2014), *Microsoft COCO: Common Objects in Context* (ECCV 2014) — định nghĩa thang đo đối tượng nhỏ $AP_s$ với diện tích $\text{area} < 32^2 = 1024\text{ px}^2$.
  - Buchner, J. (2013–2023), *ImageHash: Perceptual Image Hashing in Python* (`pHash`, `dHash`, `colorhash`) kết hợp phân loại tuyến tính chuẩn hóa (`StandardScaler` + `LogisticRegression` trong `scikit-learn`).
- **Lý do chọn phương pháp:** Xếp hạng bằng đặc trưng ảnh và nhãn dev, chạy trên CPU; không dùng nhãn pool trong script xếp hạng. YOLOv8n chỉ được bổ sung ở bước hậu kiểm, không dùng để thay đổi lựa chọn đã khóa. Tham khảo [Ultralytics Predict](https://docs.ultralytics.com/modes/predict/) cho cấu hình inference.

### Dữ liệu và quyền sử dụng

- **Nguồn dữ liệu:** Bộ dữ liệu **MS COCO 2017 (`val2017`)** tại [cocodataset.org](https://cocodataset.org) (file `instances_val2017.json` và ảnh JPEG tương ứng).
- **Lý do chọn dữ liệu:** COCO `val2017` có nhãn bounding box chuẩn cho lớp `person` (`category_id = 1`) với thông số kích thước `bbox` và `area` chính xác đến từng pixel, giúp định nghĩa và xác minh khách quan người nhỏ/cực nhỏ sau khi khóa danh sách.
- **Cách chia tập & quy mô:**
  - Từ 5.000 ảnh của COCO `val2017`, lọc ra **994 ảnh** có ít nhất một người nhỏ ($\text{area} < 1024\text{ px}^2$, chiều cao $h \ge 10\text{ px}$).
  - **`pool` (50 ảnh):** Lấy mẫu ngẫu nhiên với `seed = 102` (file [data/pool_candidates.csv](data/pool_candidates.csv)), lưu tại `data/images/pool/` và kê khai đầy đủ 50 dòng với `role=pool` trong [data_manifest.csv](data_manifest.csv).
  - **`dev` (10 ảnh):** Tách từ các ảnh còn lại trong `val2017`, **không trùng `image_id` với `pool`**, gồm 5 ảnh dương tính theo tiêu chí kích thước (có người cực nhỏ $h < 20\text{ px}$) và 5 ảnh âm tính (chỉ có người $h \ge 25\text{ px}$), lưu tại [data/dev_split.csv](data/dev_split.csv) và `data/images/dev/`. Chưa kiểm tra độc lập theo cảnh/chuyến; nhãn dev chưa biểu diễn lỗi bỏ sót của detector.
- **Giới hạn dữ liệu:** Pool đã được lọc bằng nhãn người nhỏ trước khi chọn 50 ảnh; đây là hậu kiểm hồi cứu trên pool đã biết nhãn, không phải thử nghiệm mù trên kho chưa gán nhãn. Số lượng dev nhỏ (10 ảnh). Việc inference trước khi đọc GT trong script hậu kiểm không xóa được giới hạn này.
- **Quyền sử dụng:** Theo [điều khoản COCO](https://cocodataset.org/#termsofuse), nhãn thuộc CC BY 4.0; ảnh có nguồn Flickr và giấy phép riêng. Metadata của 4 ảnh minh chứng mới lần lượt là CC BY 2.0, CC BY-NC 2.0, CC BY-NC 2.0 và CC BY-NC-SA 2.0. Script không chọn ảnh NoDerivs để vẽ minh chứng mới. Nguồn và URL giấy phép được ghi dưới mỗi ảnh. Nhóm cần hoàn thiện ghi nhận tác giả và tuân thủ điều kiện phi thương mại/ShareAlike tương ứng trước khi chia sẻ.
- **Phần dữ liệu còn cần hoàn thiện:** `data_manifest.csv` hiện vẫn là bản gốc 50 dòng pool, đang dùng mô tả giấy phép chung; cần đối chiếu giấy phép từng ảnh, bổ sung 10 dòng dev và sửa `group_id` theo cảnh hoặc dùng `unknown` khi chưa biết. Nội dung này thuộc phần dữ liệu/quyền sử dụng của Châu; chưa ghi nhận là đã hoàn thành.

### Cài đặt và chạy lại

- **Môi trường & phiên bản thư viện:**
  - Môi trường hậu kiểm đã chạy trên máy ngày **2026-12-01**: Python `3.11.9`, PyTorch `2.15.0+cpu`, Ultralytics `8.4.215`, NumPy `2.2.6`, Pillow `11.3.0`, Matplotlib `3.10.5`. Inference dùng CPU.
  - Thư viện phương pháp hiện có trong môi trường: `ImageHash==4.3.2`, `scikit-learn==1.7.1`, `pandas==2.3.2`, `scipy==1.13.1`. Lần hậu kiểm này không chạy lại bước chọn ảnh.
  - [requirements-verification.txt](requirements-verification.txt) ghi các dependency trực tiếp của bước hậu kiểm. Đã xác minh môi trường hiện tại; chưa kiểm tra cài sạch trên máy thứ hai.
- **Thứ tự quy trình bài gốc:** các bước 01–05 thuộc phần dữ liệu và phương pháp của Châu, hiện vẫn có đường dẫn máy gốc; cần sửa nếu muốn tái dựng toàn bộ trên máy khác. Dữ liệu và danh sách khóa đã có sẵn, nên lần hậu kiểm này bắt đầu tại bước 06.
  1. `scripts/01_filter_small_persons.py` — lọc 994 ảnh có người nhỏ và chọn 50 ảnh `pool` (`seed=102`).
  2. `scripts/02_download_pool_images.py` — tải 50 ảnh `pool` về `data/images/pool/`.
  3. `scripts/03_fill_manifest.py` — điền 50 dòng vào `data_manifest.csv`.
  4. `scripts/04_prepare_dev_split.py` — tách và tải 10 ảnh `dev` độc lập (`seed=102`).
  5. `scripts/05_run_methods.py` — chạy `baseline` (`seed=16`) và `proposed` (`ImageHash` + `LogisticRegression(C=0.2, random_state=16)` + `cosine_similarity` theo tỷ trọng `0.7 * prob + 0.3 * sim_norm`), khóa top $K=10$ ảnh vào `data/selected_locked.csv` trước khi mở nhãn.
  6. `scripts/06_verify_and_report.py` — chạy YOLOv8n trên 17 ảnh khác nhau trong danh sách 20 lượt chọn, lưu dự đoán, đối chiếu GT và xuất CSV, JSON, 4 ảnh minh chứng. Logic ghép nằm trong `scripts/detector_verification.py`.
- **Lệnh chạy lại phần hậu kiểm của Dũng** (từ thư mục repo, giữ nguyên danh sách đã khóa):
  ```powershell
  .\.venv\Scripts\python.exe -X utf8 scripts\06_verify_and_report.py
  ```
- **Chạy thử vào thư mục riêng:**
  ```powershell
  .\.venv\Scripts\python.exe -X utf8 scripts\06_verify_and_report.py --output-dir .venv\verify-preview
  ```
  Chế độ thử ghi PNG/CSV/JSON trong thư mục output; các `reference` vẫn mô tả vị trí tương ứng trong gói nộp `evidence/`.
- **Trọng số:** `models/yolov8n.pt` được tải tự động khi thiếu; file model được bỏ qua trong Git. SHA256 trọng số và danh sách khóa nằm trong [detector_verification.json](evidence/detector_verification.json).

### Đối chứng và kết quả

- **Đơn vị đánh giá:** `image` ($K = 10$ ảnh mỗi phương pháp trên cùng kho ứng viên 50 ảnh `pool`).
- **Điều kiện so sánh:** Giữ nguyên ID và thứ hạng trong [data/selected_locked.csv](data/selected_locked.csv). Bổ sung detector sau kết quả bài gốc; không chọn lại ảnh và không tinh chỉnh phương pháp dựa trên hậu kiểm. Hai cách dùng cùng pool, cùng K và cùng quy tắc xác minh.
- **Quy tắc xác minh:** YOLOv8n pretrained COCO, lớp `person=0`, confidence ≥ 0,30, `imgsz=640`, `rect=False`, FP32 CPU, NMS IoU=0,70, `max_det=300`. Ghép dự đoán theo confidence giảm dần với toàn bộ GT person không crowd, mỗi dự đoán và GT chỉ được ghép một lần tại IoU ≥ 0,50. Ảnh có lỗi nếu còn ít nhất một GT người nhỏ chưa ghép. IoU ghép 0,50 khác với NMS IoU 0,70.
- **Bảng kết quả xác minh** (chi tiết từng ảnh tại [evidence/selected.csv](evidence/selected.csv)):

| Phương pháp | Cấu hình | Số ca đạt tiêu chí / Tổng ($K$) | Tỷ lệ |
| --- | --- | --- | --- |
| `baseline` | Lấy mẫu ngẫu nhiên (`seed=16`) | `6 / 10` | `60,0%` |
| `proposed` | `ImageHash` + `LogisticRegression` & `Cosine Similarity` | `5 / 10` | `50,0%` |
| **Chênh lệch (`proposed - baseline`)** | — | **-1 ảnh** | **-10,0 điểm phần trăm** |

- **Minh chứng hình ảnh trực quan:** đỏ = GT người nhỏ bị bỏ sót, xanh lá = GT người nhỏ đã ghép, xanh dương = dự đoán person. Ảnh có người nhỏ kèm tối đa 3 vùng phóng to.
  - [evidence/ev_01_proposed_true.png](evidence/ev_01_proposed_true.png) — `coco-338219` (`proposed`, `rank=1`, `verified=true`): có **4** GT người nhỏ, **3** GT chưa ghép được dự đoán.
  - [evidence/ev_02_proposed_false.png](evidence/ev_02_proposed_false.png) — `coco-110042` (`proposed`, `rank=4`, `verified=false`): có **0** GT người nhỏ đủ tiêu chí; ảnh được chọn nhưng không có lỗi mục tiêu. Thay ảnh minh chứng cũ `coco-520659` có điều khoản NoDerivs; danh sách đã chọn của hai phương pháp không đổi.
  - [evidence/ev_03_baseline_true.png](evidence/ev_03_baseline_true.png) — `coco-308587` (`baseline`, `rank=4`, `verified=true`): có **13** GT người nhỏ, **11** GT chưa ghép được dự đoán.
  - [evidence/ev_04_baseline_false.png](evidence/ev_04_baseline_false.png) — `coco-84270` (`baseline`, `rank=3`, `verified=false`): có **0** GT người nhỏ đủ tiêu chí. Không suy ra detector đúng với mọi người trong ảnh.
- **Bằng chứng máy đọc được:** [detector_predictions.json](evidence/detector_predictions.json) lưu bbox/confidence; [detector_verification.json](evidence/detector_verification.json) lưu ID GT nhỏ, GT bỏ sót, cặp ghép và IoU, cấu hình, hash, số liệu và danh sách ảnh minh chứng.

### Phân tích lỗi và bước tiếp theo

- **Phân tích ca sai (`coco-110042` — [evidence/ev_02_proposed_false.png](evidence/ev_02_proposed_false.png)):** Proposed xếp ảnh ở `rank=4`, nhưng GT không có người nhỏ đủ tiêu chí. Ảnh có lều, bảng chữ và nhiều chi tiết nền; hash và mật độ cạnh có thể phản ánh bố cục/kết cấu hơn là lỗi detector. Đây là giả thuyết giải thích, chưa được kiểm chứng bằng ablation. Dev chỉ có 10 ảnh và nhãn dev mô tả kích thước, chưa mô tả lỗi detector thật.
- **Diễn giải kết quả:** Proposed thấp hơn baseline 1 ảnh ở K=10 trong một lần lấy mẫu. Chưa đủ bằng chứng kết luận phương pháp luôn kém hơn ngẫu nhiên; không suy rộng tỷ lệ trên pool được lọc bằng nhãn sang kho ảnh chưa gán nhãn.
- **Bước tiếp theo để cải thiện:**
  1. Mở rộng tập `dev` (từ 10 lên 50–100 ảnh) và trích xuất đặc trưng đa tỷ lệ (multi-scale patch/HOG hoặc embedding cục bộ) thay vì hash toàn ảnh.
  2. Trong thử nghiệm mới, dùng nhãn lỗi detector trên dev hoặc tín hiệu confidence thấp làm đầu vào xếp hạng; khóa protocol rồi đánh giá trên pool mới với nhiều seed. YOLOv8n đã được tích hợp để hậu kiểm trong bài hiện tại.

### Demo và đóng góp

- **Phân công đóng góp (Nhóm 102):**
  - `Vũ Minh Châu - 2A202603102`: Thu thập dữ liệu COCO `val2017`, lọc kho `pool` 50 ảnh, tách 10 ảnh `dev` độc lập và kiểm tra bản quyền trong `data_manifest.csv`.
  - `Vũ Minh Châu - 2A202603102`: Xây dựng pipeline trích xuất đặc trưng `ImageHash` + mô hình `scikit-learn` (`05_run_methods.py`) và khóa danh sách chọn mẫu.
  - `Nguyễn Mạnh Dũng - 2A202603197`: Viết script xác minh hậu kiểm (`06_verify_and_report.py`), vẽ 4 ảnh minh chứng trong `evidence/`, tổng hợp bảng đối chứng và hoàn thiện báo cáo.
- **Kiểm tra thực tế ngày 2026-12-01:** Codex đã chạy `06_verify_and_report.py` trên máy, inference 17 ảnh khác nhau thuộc 20 lượt chọn, xuất 4 ảnh minh chứng và mở kiểm tra ảnh. Đã kiểm tra 20 dòng CSV, ID/rank khớp danh sách khóa, mọi reference tồn tại, hash danh sách không đổi và số liệu khớp JSON. Sau đó, Nguyễn Mạnh Dũng đã tự chạy lại script, cung cấp output baseline 6/10, proposed 5/10, chênh −10 điểm phần trăm và xác nhận phần kiểm tra của mình đã xong. Chưa ghi nhận Châu đã chạy demo.
- **Quan sát khi kiểm tra ảnh:** Dũng đã hỏi về hai bbox xanh dương chồng lên người đàn ông trong `coco-338219`. Hai dự đoán có IoU khoảng 0,661, dưới NMS IoU=0,70 nên cùng được giữ; đây là dự đoán trùng của detector. Quy tắc ghép một-một không cho một GT được tính khớp hai lần; kết quả 3 người nhỏ bị bỏ sót trong ảnh không đổi.
- **Nội dung demo cần trình bày:** chạy lệnh hậu kiểm bên trên, giải thích màu khung và đối chiếu `coco-110042` để chỉ ra ca proposed chọn sai. Bảng đối chứng là baseline 6/10, proposed 5/10, chênh −10 điểm phần trăm.
- **Trạng thái:** Phần hậu kiểm, 4 ảnh minh chứng, bảng đối chứng và báo cáo của Dũng đã hoàn thành và được kiểm tra với sự hỗ trợ của Codex. `submission.json` giữ `partial` vì phần manifest/quyền sử dụng của nhóm còn cần hoàn thiện. Kênh nộp, hạn nộp và ai gửi link theo thông báo Lab Coach.


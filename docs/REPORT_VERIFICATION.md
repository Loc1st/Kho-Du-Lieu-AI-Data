# BÁO CÁO RÀ SOÁT VÀ ĐỐI SOÁT HOÀN THIỆN ĐỒ ÁN KHO DỮ LIỆU

- **Tệp báo cáo hoàn chỉnh:** `BAO_CAO_DO_AN_KHO_DU_LIEU_2026_HOAN_CHINH.docx` (chỉnh sửa trực tiếp trên bản sao của `BAO_CAO_DO_AN_KHO_DU_LIEU_2026.docx`; tuyệt đối không ghi đè tệp gốc).
- **Thư mục hình ảnh thực tế & sơ đồ:** `docs/report_screenshots/` (18 ảnh PNG).
- **Thời điểm đối soát & chạy kiểm thử thực tế:** 24/12/2026 trên MariaDB `10.4.32-MariaDB`, Python `3.13.15` (`.venv`), máy chủ cục bộ `http://localhost:8050`.

---

## 1. Thống kê dữ liệu Excel thực tế

### 1.1 Kiểm tra toàn vẹn SHA-256 giữa hai workbook

| Đường dẫn tệp | Dung lượng (byte) | SHA-256 | Kết quả |
| --- | ---: | --- | --- |
| `du-lieu-ban-dien-thoai-viet-nam.xlsx` (thư mục gốc) | 96.715 | `156CC7ABED0CBC516F8AE2205F7842E6910D191570C03D79F1C4E6B3751FA54E` | Trùng khớp 100% |
| `data/real/raw/du-lieu-ban-dien-thoai-viet-nam.xlsx` | 96.715 | `156CC7ABED0CBC516F8AE2205F7842E6910D191570C03D79F1C4E6B3751FA54E` | Trùng khớp 100% |

Hai workbook giống hệt nhau ở cấp độ byte; không cần di chuyển hay ghi đè tệp, pipeline `etl/real_pipeline.py` đọc đúng phiên bản dữ liệu mới nhất.

### 1.2 Thống kê chi tiết 9 sheet trong workbook

| Sheet Excel | Bảng Source / DW | Dòng staging | Dòng dữ liệu | Hợp lệ / Lỗi | Phạm vi chính | Thống kê ô thiếu (`NULL`) theo cột |
| --- | --- | ---: | ---: | :---: | --- | --- |
| `Chi_tiet_san_pham` | `gia_san_pham` / `fact_gia_san_pham` | 203 | 202 | 202 / 0 | Ngày 22/12/2026; 12 thương hiệu, 132 mẫu máy, 202 SKU; 4 chuỗi (CellphoneS 103, FPT Shop 72, TGDĐ 15, Di Động Mỹ 12); giá `2.990.000`–`103.990.000` VND (TB `21.608.510` VND) | `gia_goc_vnd` (166), `giam_gia_phan_tram` (201), `diem_danh_gia` (200), `so_luot_danh_gia` (201), `luot_ban_hien_thi` (200), `khu_vuc` (187), `ram_gb` (69), `bo_nho_gb` (1) |
| `Danh_gia_khach_hang` | `danh_gia` / `fact_danh_gia` | 205 | 204 | 204 / 0 | Thu thập 22/12/2026; 14 thương hiệu, 58 mẫu máy; CellphoneS 200, TGDĐ 4; 200 có sao (190 năm sao, 10 bốn sao, TB 4,95); 108 xác thực đã mua, 96 không rõ | `gia_ban_vnd_tai_thoi_diem_thu_thap` (204), `ngay_danh_gia` (204), `bien_the_da_mua` (7), `diem_sao` (4) |
| `Thi_phan_theo_quy` | `thi_phan` / `fact_thi_phan` | 37 | 35 | 35 / 0 | 7 quý (`Q4/2024`–`Q3/2026`, **thiếu `Q4/2025`**); 6 hãng top 5 (OPPO, Samsung, Apple, Xiaomi, vivo, realme); Canalys (15) & Omdia (20); 1 dòng phụ biểu đồ bỏ qua khi nạp fact | 0 (10 cột nghiệp vụ) |
| `Thi_phan_ca_nam` | `thi_phan` / `fact_thi_phan` | 6 | 5 | 5 / 0 | Năm 2025; Omdia; Samsung 26%, Apple 20%, OPPO 18%, Xiaomi 17%, vivo 6% (tổng top 5 = 87%) | 0 |
| `Doanh_so_TMDT` | `doanh_so_tmdt` / `fact_doanh_so_tmdt` | 17 | 16 | 16 / 0 | 4 kỳ (`Q3/2025`, `Q1/2026`, `6 tháng đầu 2026`, `Q3/2026`); 3 phạm vi (Toàn ngành 2, Ngành ĐT&MTB 5, Thương hiệu toàn sàn 9); Metric trên 4 sàn TMĐT | `tang_truong_yoy` (2) |
| `Ban_le_Viet_Nam` | `ban_le` / `fact_ban_le` | 5 | 4 | 4 / 0 | Năm 2024–2025; 2 doanh nghiệp (MWG, FPT Retail), 3 chuỗi (TGDĐ gồm TopZone, Điện Máy Xanh, FPT Shop) | `tang_truong_yoy` (3), `doanh_thu_ty_vnd` (1 – FPT Shop 2024) |
| `Nguon_du_lieu` | `nguon` / `dim_nguon` | 102 | 101 | 101 / 0 | 101 mã (`SRC01`–`SRC101`), 100 URL duy nhất (1 URL TGDĐ Galaxy A17 dùng chung cho giá & đánh giá, phân biệt qua `loai_du_lieu`); Tin cậy: Cao (1), TB–cao (36), TB (64) | 0 |
| `Tu_dien_du_lieu` | `staging_excel` | 88 | 87 | 87 / 0 | Mô tả 87 cột trên 9 sheet | 0 |
| `Huong_dan` | `staging_excel` | 20 | 20 | 20 / 0 | Quy ước, grain, lưu ý giới hạn dữ liệu | 0 |
| **Tổng cộng** | **6 Dim (310) + 5 Fact (466) = 776 dòng cốt lõi** | **683** | **674** | **674 / 0** | **17 thương hiệu, 173 mẫu máy, 11 kỳ/ngày, 2 kênh, 6 nhãn chuỗi, 101 mã nguồn** | **Không nội suy, giữ nguyên 100% ô NULL** |

### 1.3 Phân biệt bản chất và đơn vị 5 nhóm chỉ tiêu

1. **Giá niêm yết (`fact_gia_san_pham`):** Đơn vị VND (số nguyên), snapshot ngày `22/12/2026`, không phải giá giao dịch thực sau khuyến mãi tại quầy, không cộng gộp và cơ cấu 66/202 dòng Apple không đại diện thị phần.
2. **Đánh giá khách hàng (`fact_danh_gia`):** 204 đánh giá công khai ẩn danh (`KH0001`–`KH0204`), điểm sao 1–5 (non-additive, TB tính trên 200 dòng có sao), ngày đánh giá và giá tại thời điểm thu thập là `NULL` 100%, có lẫn câu hỏi về hàng/khuyến mãi.
3. **Thị phần xuất xưởng (`fact_thi_phan`):** Tỷ lệ thập phân (hiển thị %), đo lượng xuất xưởng vào kênh (**sell-in**) của top 5 hãng tại Việt Nam (không phải sell-out), khuyết `Q4/2025` không nội suy, tách riêng quý và cả năm 2025.
4. **Doanh số TMĐT (`fact_doanh_so_tmdt`):** Đơn vị tỷ VND và `% YoY`, nguồn Metric trên 4 sàn; ba phạm vi *Toàn ngành*, *Ngành Điện thoại & Máy tính bảng* và *Thương hiệu (toàn sàn)* có phạm vi giao nhau và *6 tháng đầu 2026* bao trùm *Q1/2026*, nên tuyệt đối không cộng dồn.
5. **Doanh thu chuỗi bán lẻ (`fact_ban_le`):** Đơn vị tỷ VND và số cửa hàng cuối năm (semi-additive qua trục thời gian); doanh thu toàn chuỗi gồm nhiều ngành hàng (điện máy, laptop, phụ kiện...), không tách riêng điện thoại; FPT Shop 2024 giữ `NULL` doanh thu.

---

## 2. Kết quả chạy ứng dụng, đối soát và kiểm thử thực tế

Toàn bộ lệnh dưới đây được thực thi trực tiếp trong phiên làm việc (không tái sử dụng log cũ):

1. `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` → Thành công (mã thoát 0; `SQLAlchemy 2.1.8`, `PyMySQL 1.2.3`, `cryptography 50.0.2`, `openpyxl 3.1.5`).
2. Khởi động dịch vụ MariaDB cục bộ (`10.4.32-MariaDB`) và kiểm tra bằng `.\.venv\Scripts\python.exe -m common.check_connection` → Thành công (`phone_real_source present`, `phone_real_dw present`).
3. `.\.venv\Scripts\python.exe run_all.py real-all` → Thành công (mã thoát 0):
   - **Phiên ETL chính:** `run_id = 96d462de315240f7b8036db6f797fd6b`, `staging = 683`, 11 bảng cốt lõi nạp đúng **776 bản ghi** (`thuong_hieu: 17`, `san_pham: 173`, `thoi_gian: 11`, `kenh: 2`, `chuoi: 6`, `nguon: 101`, `gia_san_pham: 202`, `danh_gia: 204`, `thi_phan: 40`, `doanh_so_tmdt: 16`, `ban_le: 4`).
   - **Phiên kiểm thử chạy lặp (idempotent):** `run_id = 0d2eec74e6e245aabc7abf2d6a217fbf`, giữ nguyên tuyệt đối 776 bản ghi trên 11 bảng mỗi CSDL.
   - **Kiểm thử Data Quality & Pipeline (`tests/run_dq_tests.py`):** **8/8 PASS**:
     - `Excel, NULL, provenance và staging`: PASS – 466 dòng nghiệp vụ, 101 tham chiếu, 683 dòng staging
     - `Từng bản ghi Source ↔ DW`: PASS – 11 bảng, 776 bản ghi
     - `Trùng khóa nghiệp vụ`: PASS – 5 grain có khóa duy nhất
     - `Khóa ngoại`: PASS – 47 khóa ngoại (25 Source/Staging + 22 DW), không có khóa mồ côi
     - `OLAP Source ↔ DW`: PASS – `gia_san_pham=35`, `danh_gia=58`, `thi_phan=40`, `doanh_so_tmdt=16`, `ban_le=4`
     - `Từ chối giá âm và rollback`: PASS – Giá âm bị loại trong bộ nhớ, rollback giữ nguyên snapshot hai DB
     - `Chặn snapshot rỗng và sụt dòng`: PASS – Sheet rỗng và thiếu 1/5 dòng thị phần năm bị từ chối, Source/DW giữ nguyên
     - `Import idempotent`: PASS – Snapshot 11 bảng mỗi DB giữ nguyên sau lần import lặp
4. `.\.venv\Scripts\python.exe -m unittest discover -v` → **10/10 PASS** trong `0.525s` (`test_real_workbook`, `test_web`, `test_scd2`).
5. `.\.venv\Scripts\python.exe web_app.py` (cổng `8050`) + `.\.venv\Scripts\python.exe -m tests.api_smoke --base-url http://127.0.0.1:8050` → **PASS** toàn bộ 5 fact, bộ lọc, NULL, audit ETL, SQL Playground (kể cả giới hạn 500 dòng và chặn 400/404) và `/api/run_tests`.
6. Kiểm thử E2E trình duyệt bằng Chrome Headless CDP (`node tests/browser_smoke.mjs`) trên `http://127.0.0.1:8050` → **PASS**, `javascriptErrors: []`, xác nhận đủ 5 dataset (`gia_san_pham` lọc Apple = 66 dòng, `danh_gia = 204`, `thi_phan = 35` theo quý và `5` theo năm, `doanh_so_tmdt = 16`, `ban_le = 4`), khoảng trống `Q4/2025` (`missingQuarter: true`), SQL Playground (`2,17 ms · 12 dòng`), responsive mobile `390px` (`documentWidth: 390`) và khôi phục sạch sau lỗi API 503.

### 2.1 Kết quả Benchmark thực tế (`output/real/benchmark.csv`, 5 lần đo, trung vị ms)

| Truy vấn | Dòng Source | Dòng DW | Khớp | Số lần đo | Source (ms) | DW (ms) | Chênh lệch (DW − Source) |
| --- | ---: | ---: | :---: | ---: | ---: | ---: | ---: |
| `gia_san_pham` | 35 | 35 | Có | 5 | 1,074 | 0,950 | −0,124 ms |
| `danh_gia` | 58 | 58 | Có | 5 | 1,012 | 1,139 | +0,127 ms |
| `thi_phan` | 40 | 40 | Có | 5 | 0,652 | 0,680 | +0,028 ms |
| `doanh_so_tmdt` | 16 | 16 | Có | 5 | 0,424 | 0,407 | −0,017 ms |
| `ban_le` | 4 | 4 | Có | 5 | 0,313 | 0,290 | −0,023 ms |

**Nhận xét:** Kết quả đo thực tế không chứng minh DW nhanh hơn Source (cả 5 truy vấn đều < 1,15 ms, DW nhanh hơn nhẹ ở 3 truy vấn và chậm hơn nhẹ ở 2 truy vấn do quy mô dữ liệu 466 dòng nghiệp vụ nằm gọn trong bộ đệm RAM và số phép nối hai phía tương đương). Báo cáo Word đã trình bày trung thực kết luận này.

---

## 3. Các nội dung báo cáo Word đã chỉnh sửa

### 3.1 Thành phần giữ nguyên từ mẫu gốc (`BAO_CAO_DO_AN_KHO_DU_LIEU_2026.docx`)
- Trang bìa ngoài, trang bìa phụ, logo VKU (`image1.png`), thông tin trường – khoa, danh sách 5 sinh viên, giảng viên hướng dẫn (ThS. Mai Lam), tên đề tài đã được phê duyệt, trang *Lời cảm ơn* và trang *Nhận xét của giảng viên hướng dẫn*.
- Hệ thống style gốc (`Times New Roman`, 13pt, giãn dòng 1.5, lề chuẩn, `Heading1`–`Heading5` đánh số chương mục tự động, `TableGrid` với nền tiêu đề `#ACB9CA`, `Caption`).
- 3 hình lý thuyết chung còn đúng ở Chương 1 (`image3.png` – Data Warehousing, `image4.png` – ETL, `image5.png` – OLAP Cube).

### 3.2 Các nội dung đã cập nhật, bổ sung và loại bỏ
- **Mục lục tự động & Đánh số trang:** Bổ sung *Mục lục*, *Danh mục hình ảnh*, *Danh mục bảng biểu* và đánh số trang phần nội dung bằng Microsoft Word COM Automation.
- **Phần Mở đầu:** Viết lại lý do chọn đề tài, mục đích, phương pháp và phạm vi nghiên cứu theo bộ dữ liệu thực; loại bỏ hoàn toàn đoạn cũ nói về *script PHP*, *cửa hàng trực tuyến 01/01/2024–20/11/2026* và *60.000 đơn hàng mô phỏng*.
- **Chương 1 – Cơ sở lý thuyết:** Loại bỏ `PHP`, `shop_oltp`, `shop_dw`, `Fact_Sales` và ảnh SSIS lạc đề (`image2.png`); bổ sung lý thuyết **Galaxy Schema (Fact Constellation)**, phân tích **Grain** và tính cộng gộp (**Additive / Semi-additive / Non-additive**); làm rõ phạm vi SCD Type 2 (chỉ có demo CLI trên schema mô phỏng cũ, không triển khai trên dữ liệu thực).
- **Chương 2 – Phân tích thiết kế:** Viết lại toàn bộ theo 5 chủ đề dữ liệu thực; bổ sung bảng thống kê 9 sheet Excel và bảng phân biệt 5 nhóm chỉ tiêu/giới hạn nguồn; cập nhật kiến trúc 4 lớp (`Excel → Staging & ETL → Source & Galaxy DW → OLAP Views & MVC Dashboard`); vẽ lại từ SQL thực tế sơ đồ **ERD `phone_real_source`** (15 bảng, 25 FK), **Galaxy Schema `phone_real_dw`** (6 Dim, 5 Fact, 22 FK, 5 Views) và **Pipeline ETL**; cập nhật đầy đủ Data Dictionary, Mapping Excel–Source–DW, Bus Matrix, phân biệt chức năng thực tế với hướng phát triển.
- **Chương 3 – Triển khai và kiểm thử:** Cập nhật môi trường (`Python 3.13.15`, `MariaDB 10.4.32`, các lệnh chạy thực tế); thay toàn bộ ảnh mô phỏng cũ bằng 14 ảnh chụp 1920×1080 thực tế từ ứng dụng đang chạy kèm phân tích số liệu; cập nhật 5 truy vấn SQL/OLAP chính xác từ `sql/08_real_olap_queries.sql`; cập nhật bảng kiểm thử đa tầng (8/8 DQ, 10/10 unittest, API smoke, Chrome CDP) và bảng Benchmark 5 lần đo thực tế.
- **Kết luận, Hạn chế, Hướng phát triển & Tài liệu tham khảo:** Tổng kết trung thực thành quả và 4 nhóm hạn chế thực tế; bổ sung mục *Tài liệu tham khảo* gồm sách chuyên khảo, tài liệu kỹ thuật và các URL nguồn công khai thực từ `Nguon_du_lieu`.
- **Đề xuất tên đề tài mới (tham khảo riêng, không tự sửa trang bìa gốc):** Nếu giảng viên cho phép điều chỉnh tên đề tài phản ánh sát hơn phạm vi dữ liệu thị trường công khai hiện tại, nhóm có thể đề xuất: *“Xây dựng Kho dữ liệu (Data Warehouse) kiến trúc Galaxy Schema và Hệ thống phân tích OLAP, trực quan hóa thị trường điện thoại Việt Nam từ dữ liệu công khai”*.

---

## 4. Danh sách hình ảnh và sơ đồ đã thay thế (`docs/report_screenshots/`)

Các ảnh cũ của phiên bản mô phỏng (`image2.png` và `image6.png`–`image19.png` trong bản báo cáo gốc) đã được gỡ bỏ khỏi bản sao hoàn chỉnh và thay thế bằng 18 hình ảnh thực tế / sơ đồ chuẩn hóa dưới đây (kết hợp giữ 3 hình lý thuyết chung Chương 1):

| Thứ tự hình trong báo cáo | Tệp ảnh | Độ phân giải | Nội dung |
| :---: | --- | :---: | --- |
| Hình 1–3 | *(Giữ nguyên `image3.png`, `image4.png`, `image5.png` từ bản gốc)* | Gốc | Lý thuyết chung Chương 1: Data Warehousing, Quy trình ETL, Khối OLAP |
| Hình 4 | `docs/report_screenshots/fig_2_1_kien_truc_he_thong.png` | 3200×1378 | Sơ đồ kiến trúc tổng thể 4 lớp (Source–Staging–ETL–DW–OLAP–Dashboard) |
| Hình 5 | `docs/report_screenshots/fig_2_2_erd_source.png` | 3440×2226 | Sơ đồ ERD cơ sở dữ liệu nguồn `phone_real_source` (từ `06_real_schema.sql`) |
| Hình 6 | `docs/report_screenshots/fig_2_3_galaxy_schema_dw.png` | 3440×2026 | Sơ đồ Galaxy Schema kho dữ liệu `phone_real_dw` & 5 View OLAP |
| Hình 7 | `docs/report_screenshots/fig_2_4_pipeline_etl.png` | 3200×1180 | Sơ đồ quy trình Pipeline ETL, kiểm tra DQ, Rollback & Atomic Publish |
| Hình 8 | `docs/report_screenshots/13_cau_truc_database_source_dw.png` | 1920×1080 | Cấu trúc CSDL thực tế `phone_real_source` và `phone_real_dw` từ `information_schema` |
| Hình 9 | `docs/report_screenshots/10_ket_qua_etl.png` | 1920×1080 | Giao diện Tab ETL & Data Quality: Nhật ký nhập workbook & bảng theo sheet |
| Hình 10 | `docs/report_screenshots/11_ket_qua_data_quality.png` | 1920×1080 | Kết quả thống kê ô NULL theo 9 sheet, dòng lỗi (0) và 8/8 ca kiểm thử DQ |
| Hình 11 | `docs/report_screenshots/01_dashboard_tong_quan.png` | 1920×1080 | Dashboard tổng quan – Sản phẩm và giá niêm yết (202 dòng, 12 hãng) |
| Hình 12 | `docs/report_screenshots/02_phan_tich_gia_san_pham.png` | 1920×1080 | Phân tích giá niêm yết lọc theo chuỗi FPT Shop (72 dòng, 10 hãng) |
| Hình 13 | `docs/report_screenshots/03_phan_tich_danh_gia_khach_hang.png` | 1920×1080 | Phân tích đánh giá khách hàng ẩn danh (204 đánh giá, 200 có sao, TB 4,95) |
| Hình 14 | `docs/report_screenshots/04_phan_tich_thi_phan.png` | 1920×1080 | Diễn biến thị phần xuất xưởng theo quý Q4/2024–Q3/2026 (khuyết Q4/2025) |
| Hình 15 | `docs/report_screenshots/04b_phan_tich_thi_phan_ca_nam_2025.png` | 1920×1080 | Thị phần xuất xưởng smartphone cả năm 2025 theo Omdia |
| Hình 16 | `docs/report_screenshots/05_phan_tich_doanh_so_tmdt.png` | 1920×1080 | Phân tích doanh số TMĐT trên 4 sàn theo công bố Metric |
| Hình 17 | `docs/report_screenshots/06_phan_tich_doanh_thu_chuoi_ban_le.png` | 1920×1080 | Phân tích doanh thu toàn chuỗi bán lẻ và số cửa hàng cuối năm |
| Hình 18 | `docs/report_screenshots/07_bo_loc_da_chieu_olap.png` | 1920×1080 | Kết quả lọc đa chiều Dice (Apple × CellphoneS × >=25 triệu → 35 dòng) |
| Hình 19 | `docs/report_screenshots/08_ket_qua_truy_van_olap.png` | 1920×1080 | Kết quả thực thi truy vấn OLAP trên `vw_gia_san_pham` (35 dòng, 2,7 ms) |
| Hình 20 | `docs/report_screenshots/09_sql_playground.png` | 1920×1080 | Giao diện SQL Playground thực thi truy vấn mẫu trên `vw_danh_gia` (58 dòng, 3,63 ms) |
| Hình 21 | `docs/report_screenshots/12_benchmark_source_dw.png` | 1920×1080 | Kết quả đối soát kiểm thử và bảng Benchmark Source ↔ DW trên giao diện Web |

---

## 5. Các vấn đề còn tồn tại & Lưu ý kiểm định

1. **Lỗi nhãn nhỏ trên giao diện biểu đồ thị phần quý (`web/app.js`):** Trong hàm `renderChart` (`web/app.js` dòng 186–195), khi `dataset === 'thi_phan'` và `loai_ky === 'Quý'`, mã nguồn đặt tiêu đề `· theo quý` ở dòng 186 nhưng ngay sau đó nhánh `else if (dataset === 'thi_phan')` ghi đè thành `· cả năm`. Vì ràng buộc không sửa mã nguồn khi ứng dụng đang hoạt động đúng nghiệp vụ, nhóm giữ nguyên mã nguồn gốc và ghi chú rõ điểm này trong cả Chương 3 và Kết luận của báo cáo.
2. **Môi trường MariaDB cục bộ:** Máy chủ MariaDB (XAMPP) cần được khởi động trước khi chạy `run_all.py` hoặc `web_app.py`; không thay đổi mật khẩu hay công khai tệp `.env`.
3. **Giới hạn vốn có của bộ dữ liệu công khai:** Quy mô nhỏ (466 dòng nghiệp vụ), chỉ 1 ngày snapshot giá (`22/12/2026`), thiếu `Q4/2025` thị phần quý, thiếu 100% ngày đánh giá tuyệt đối & giá mua ở sheet đánh giá, thiếu doanh thu 2024 FPT Shop, chưa xác minh tự động trực tuyến nội dung từng URL gốc, và chưa có Incremental Load/SCD2 thực.
4. **Kiểm tra bố cục trực quan tệp Word:** Đã cập nhật Mục lục (`1 TOC`), Danh mục hình (`21 Hình`), Danh mục bảng (`17 Bảng`), đánh số trang (`61 trang` PDF) và xuất PDF kiểm tra bố cục trực quan qua Microsoft Word COM Automation (`Version 16.0`). Đã đối soát trực quan các trang bìa, lời cảm ơn, mục lục, danh mục hình/bảng, sơ đồ Chương 2, bảng biểu, ảnh chụp Chương 3, Benchmark, Kết luận và Tài liệu tham khảo: không tràn lề, không lỗi font tiếng Việt, không sót ký tự định dạng thô, đánh số CHƯƠNG 1 – CHƯƠNG 3, Hình 1–21 và Bảng 1–17 liên tục chính xác. (Lưu ý: không kiểm tra trực quan toàn bộ 61/61 trang đơn lẻ mà rà soát có hệ thống các cụm trang trọng yếu gồm trang 1–14, 21–30, 33–43 và 54–61.)

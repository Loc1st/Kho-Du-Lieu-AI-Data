# Báo cáo triển khai dữ liệu thực

## Kiến trúc

`Excel → phone_real_source.staging_excel → kiểm tra và chuẩn hóa → phone_real_source → phone_real_dw → view OLAP → MVC Dashboard/API`.

ETL dùng `openpyxl` đọc 9 sheet. Staging lưu JSON theo lần chạy, sheet và số dòng Excel. `etl_run`, `etl_sheet` và `etl_reject` lưu SHA-256, trạng thái, số ô thiếu và lý do từ chối. Một giao dịch InnoDB cập nhật snapshot Source và DW trên cùng máy chủ. Khóa ETL tuần tự hóa các lượt nạp. Lỗi kiểm tra giữ snapshot đã công bố. Chạy lặp giữ nguyên các khóa và nội dung snapshot, đồng thời ghi audit mới.

## Kiểm tra trước khi công bố

- Sáu sheet nghiệp vụ phải có dữ liệu. ETL từ chối nếu số dòng hợp lệ của bất kỳ sheet nào giảm quá 10% so với snapshot đang công bố, kể cả hai sheet thị phần dùng chung fact. Kiểm tra sụt dòng cần một snapshot trước đó.
- Giá niêm yết tối đa bằng giá gốc khi giá gốc có mặt. Khi đủ cả hai giá và tỷ lệ giảm, tỷ lệ phải khớp với mức giảm tính từ giá trong dung sai 0,5 điểm phần trăm. Các ô giá gốc và tỷ lệ giảm thiếu vẫn là NULL.
- Tổng thị phần theo kỳ, phạm vi và tổ chức công bố có thể dưới 100%. Ngưỡng trên là 100% cộng dung sai 0,5 điểm phần trăm cho mỗi dòng. Phạm vi NULL tạo nhóm riêng, còn thị phần NULL bị từ chối như thiếu chỉ tiêu bắt buộc.

## Mapping và số dòng đã nạp

| Excel | Fact DW | Grain | Dòng |
| --- | --- | --- | ---: |
| `Chi_tiet_san_pham` | `fact_gia_san_pham` | SKU × chuỗi × người bán × ngày thu thập | 202 |
| `Danh_gia_khach_hang` | `fact_danh_gia` | Mã đánh giá | 204 |
| `Thi_phan_theo_quy` | `fact_thi_phan` | Quý × hãng × tổ chức công bố | 35 |
| `Thi_phan_ca_nam` | `fact_thi_phan` | Năm × hãng × tổ chức công bố | 5 |
| `Doanh_so_TMDT` | `fact_doanh_so_tmdt` | Kỳ × phạm vi × hãng/ngành × kênh × tổ chức công bố | 16 |
| `Ban_le_Viet_Nam` | `fact_ban_le` | Năm × doanh nghiệp × chuỗi | 4 |
| `Nguon_du_lieu` | `dim_nguon` | Mã nguồn, đối chiếu URL và loại dữ liệu | 101 |
| `Tu_dien_du_lieu`, `Huong_dan` | Staging | 87 dòng từ điển, 20 dòng hướng dẫn | 107 |

- Source có 5 bảng nghiệp vụ cùng tên với fact khi bỏ tiền tố `fact_`. Kho có 6 dimension dùng chung gồm `dim_thuong_hieu` (17), `dim_san_pham` (173 mẫu trên các hãng), `dim_thoi_gian` (11 kỳ/ngày), `dim_kenh` (2), `dim_chuoi` (6 nhãn theo nguồn) và `dim_nguon` (101 mã, 100 URL). Một URL dùng cho cả giá và đánh giá, được phân biệt bằng loại dữ liệu.
- `dim_thoi_gian` giữ riêng ngày, quý, năm và nửa năm. `fact_danh_gia` liên kết ngày thu thập và có khóa ngày đánh giá tùy chọn. Mẫu máy được đối chiếu theo hãng và tên mẫu chuẩn hóa NFC, bỏ khoảng trắng đầu cuối và thống nhất hoa/thường. SKU niêm yết và biến thể ghi trong đánh giá được giữ riêng ở từng fact.
- 683 dòng staging gồm cả tiêu đề và phần phụ của sheet quý. 466 dòng nghiệp vụ nạp thành công, 0 dòng lỗi trong workbook gốc. Bảng phụ biểu đồ được giữ ở staging và bỏ qua khi nạp fact.
- Tiền niêm yết dùng VND nguyên. Tiền tổng hợp dùng DECIMAL theo tỷ VND. Phần trăm lưu dưới dạng tỷ lệ thập phân. Kho giữ NULL, gồm 166 giá gốc, 69 RAM, toàn bộ 204 ngày đánh giá và 204 giá trong sheet đánh giá, 4 số sao và 1 doanh thu chuỗi.

## Chức năng trước và sau

| Trước | Sau |
| --- | --- |
| Hóa đơn, giá vốn, lợi nhuận và trả hàng mô phỏng | Phân tích sản phẩm, giá, đánh giá, thị phần, TMĐT và chuỗi bán lẻ theo grain công bố |
| ETL từ generator và các bảng giao dịch | Nhập Excel qua staging, lưu dòng nguồn và theo dõi lỗi |
| Báo cáo OLAP và benchmark dữ liệu giao dịch | 5 nhóm OLAP đối soát Source/DW và benchmark có số đo thực tế |
| Thay đổi SCD2 từ Dashboard | Demo CLI riêng trên schema mô phỏng vì workbook thiếu lịch sử thay đổi khu vực |
| SQL Playground trên database mô phỏng | SELECT trên hai database thực, kết quả tối đa 500 dòng |

## Bằng chứng kiểm thử

- MariaDB 10.4.32. SHA-256 workbook `156cc7abed0cbc516f8ae2205f7842e6910d191570c03d79f1c4e6b3751fa54e`. Lần nhập của lượt xác minh `7c554e75d777484ca5bafdb1b8471c0e`.
- `real-all` trả mã 0, đạt 8/8 kiểm tra DQ. Kiểm thử live xác nhận sheet giá rỗng và mất 1/5 dòng thị phần năm đều bị từ chối. Audit ghi lỗi và 776 bản ghi trên 11 bảng mỗi schema giữ nguyên. Kiểm tra 47 khóa ngoại, 5 khóa nghiệp vụ và chạy lặp đều đạt.
- 5/5 truy vấn OLAP khớp Source/DW, lần lượt 35, 58, 40, 16 và 4 dòng. Benchmark đo 5 lần mỗi truy vấn và ghi trung vị vào CSV.
- HTTP smoke lấy số dòng và trường đối soát từ Source. Kiểm thử hồi quy với số liệu cố định chỉ áp dụng khi SHA-256 khớp workbook phát hành. Kết quả đạt cho 5 fact, bộ lọc, NULL, ETL/DQ và SQL Playground. Bộ unittest đạt 10/10, gồm các ca sheet rỗng, giá, dung sai và nhóm thị phần.
- Chrome headless 159 đã đạt kiểm tra giao diện 390 px và chuyển nhóm dữ liệu trong đợt kiểm thử giao diện của bản triển khai trước.
- CSV kiểm chứng được tạo lại khi chạy lệnh, gồm `output/real/data_quality.csv`, `output/real/benchmark.csv` và `output/real/olap_*.csv`.

## Giới hạn

Workbook chỉ có một ngày snapshot giá. Các số thị phần top 5, gồm nguồn thứ cấp, là sell-in. Q4/2025 thiếu và không được nội suy. Đánh giá là mẫu công khai có cả câu hỏi. TMĐT có phạm vi và kỳ giao nhau, nên Dashboard trình bày từng chỉ tiêu. Doanh thu bán lẻ là tổng theo chuỗi, gồm nhiều ngành hàng. URL được bảo toàn từ workbook và đối chiếu với danh mục nguồn. Kiểm thử sử dụng workbook cục bộ, chưa xác minh độc lập nội dung từng trang nguồn hoặc chạy trên Oracle MySQL.

## Tệp thay đổi

**Bản sửa sau `d663631`** — sửa `etl/real_workbook.py`, `etl/real_pipeline.py`, `tests/api_smoke.py`, `tests/run_dq_tests.py` và báo cáo này. Thêm `tests/test_real_workbook.py`.

**Tạo** — `REAL_DATA_IMPLEMENTATION_REPORT.md`, `etl/real_workbook.py`, `etl/real_pipeline.py`, `sql/06_real_schema.sql`, `sql/07_real_olap_views.sql`, `sql/08_real_olap_queries.sql`.

**Sửa**

- Gốc — `.env.example`, `.gitignore`, `README.md`, `requirements.txt`, `run_all.py`, `web_app.py`.
- ETL và kết nối — `analysis/benchmark.py`, `common/check_connection.py`, `common/db.py`, `etl/demo_scd2.py`, `etl/extract.py`, `etl/load.py`, `etl/pipeline.py`, `etl/transform.py`, `generator/generate_data.py`.
- MVC và Dashboard — `mvc/controllers/etl_controller.py`, `mvc/controllers/router.py`, `mvc/controllers/sql_controller.py`, `mvc/models/base.py`, `mvc/models/etl_model.py`, `mvc/models/olap_model.py`, `mvc/models/sql_model.py`, `web/app.js`, `web/index.html`.
- Kiểm thử — `tests/api_smoke.py`, `tests/browser_smoke.mjs`, `tests/run_dq_tests.py`, `tests/test_web.py`.

**Xóa**

- Tài liệu cũ — `HUONG_DAN_CHAY_VA_SU_DUNG_WEB.md`, `PHONE_SALES_IMPLEMENTATION_REPORT.md`, `PROJECT_STATE.md`.
- Dữ liệu sinh viên — `data/DangKyHocPhan.csv`, `data/GiangVien.csv`, `data/HocKy.csv`, `data/HoSoTuyenSinh.csv`, `data/Khoa.csv`, `data/LichSuChuyenNganh.csv`, `data/LopHocPhan.csv`, `data/MonHoc.csv`, `data/Nganh.csv`, `data/PhuongThucXetTuyen.csv`, `data/SinhVien.csv`, `data/error_manifest.json`.
- Tài liệu phụ cũ — `docs/ARCHITECTURE.md`, `docs/DATA_DICTIONARY.md`, `docs/DATA_IMPLEMENTATION_NOTES.md`, `docs/KICH_BAN_DEMO_VA_THUYET_TRINH.md`, `docs/PHONE_IMPLEMENTATION_PLAN.md`, `docs/Proposal_Kho_du_lieu_giao_duc_hoan_chinh.docx`, `docs/VERIFICATION_NOTES.md`, `docs/WEB_REVIEW.md`, `docs/mapping.md`.
- MVC mô phỏng — `mvc/controllers/scd2_controller.py`, `mvc/models/scd2_model.py`.
- Kết quả chạy đề tài cũ — `output/benchmark_result.csv`, `output/etl_data_quality_latest.csv`, `output/etl_log_latest.csv`, `output/olap_q1a_rollup_khoa_mon.csv`, `output/olap_q1b_top15_mon_rot_cao.csv`, `output/olap_q1c_drilldown_namhoc_hocky.csv`, `output/olap_q2_dice_nganh_phuongthuc.csv`, `output/olap_q3_tuong_quan_dau_vao_hk1.csv`, `output/olap_q4_xu_huong_tuyen_sinh.csv`, `output/olap_q5_ket_qua_theo_tinh_thanh.csv`.
- SQL và giao diện tĩnh cũ — `output/test_cases_result.csv`, `sql/03_procedures.sql`, `sql/04_olap_views.sql`, `sql/05_olap_queries.sql`, `web/build_standalone.py`, `web/dashboard_standalone.html`.

Workbook đã có trong Git index trước khi bắt đầu. `.env`, workbook, database cũ và dữ liệu mô phỏng hiện có được giữ nguyên.

## Lệnh chạy

```powershell
python -m pip install -r requirements.txt
python run_all.py real-all
python web_app.py
```

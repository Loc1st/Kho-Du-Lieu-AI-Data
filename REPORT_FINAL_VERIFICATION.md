# BÁO CÁO NGHIỆM THU VÀ KIỂM ĐỊNH CUỐI CÙNG (FINAL VERIFICATION)

- **Báo cáo Word hoàn chỉnh:** `BAO_CAO_DO_AN_KHO_DU_LIEU_2026_FINAL.docx` (biên tập dựa trên mẫu gốc `BAO_CAO_DO_AN_KHO_DU_LIEU_2026.docx` và bản `HOAN_CHINH.docx`; bảo toàn nguyên vẹn toàn bộ tệp gốc, workbook, `.env`, cơ sở dữ liệu MariaDB và không tự động commit/push Git).
- **Bản PDF xuất trực tiếp từ Word COM Automation:** `BAO_CAO_DO_AN_KHO_DU_LIEU_2026_FINAL.pdf` (**92 trang**, gồm 67 trang nội dung chính từ bìa đến hết Tài liệu tham khảo — 56 trang thân bài từ Mở đầu đến Tài liệu tham khảo — và 25 trang Phụ lục A, B, C).
- **Thư mục sơ đồ có thể chỉnh sửa (SVG/PNG/Mermaid/Draw.io):** `docs/report_diagrams/` (9 sơ đồ + tệp đối chiếu khóa ngoại `fk_reconciliation.md`).
- **Thư mục ảnh chụp thực tế:** `docs/report_screenshots/` (17 ảnh sử dụng trong Chương 3, gồm ảnh ứng dụng `http://localhost:8050`, ảnh thực tế `phpMyAdmin` và biểu đồ cột nhóm Benchmark).
- **Thời điểm nghiệm thu:** 24/12/2026 trên Windows, MariaDB `10.4.32-MariaDB`, Python `3.13.15` (`.venv`), Microsoft Word COM `Version 16.0`.

---

## 1. Các lỗi phát hiện trong báo cáo cũ và các thay đổi đã thực hiện

### 1.1 Lỗi đã phát hiện và khắc phục từ `BAO_CAO_DO_AN_KHO_DU_LIEU_2026.docx` và `HOAN_CHINH.docx`
1. **Nội dung lỗi thời / mô phỏng (trong bản gốc):** Đã loại bỏ hoàn toàn các nội dung về PHP, `shop_oltp`, `shop_dw`, `Fact_Sales`, 60.000 đơn hàng mô phỏng, `fact_ban_hang`, `fact_tra_hang`, `vw_sales_net`, 90 `raw_import_error`, ảnh SSIS lạc đề (`image2.png`) và các ảnh Dashboard mô phỏng cũ.
2. **Định dạng font chữ và in đậm (trong bản `HOAN_CHINH.docx`):** Bản trước còn sử dụng `Consolas` cho tên bảng/mã nguồn, chữ in đậm (`Bold`/`BoldCs`) trên tiêu đề và từ khóa, nền tiêu đề bảng màu xanh `#ACB9CA` và ký hiệu dấu tích `✓` trong Bus Matrix. Bản `FINAL.docx` đã chuyển **100% sang Times New Roman kiểu Regular (không in đậm, không chữ màu, không tô sáng, không gạch chân)** trên toàn bộ văn bản chỉnh sửa được, kể cả trang bìa, tiêu đề chương mục, bảng biểu, chú thích, mã SQL, mục lục, phụ lục và trường tự động; Bus Matrix dùng ký hiệu chuẩn `X`, `X*`, `X (2)`, `G`, `-`.
3. **Sơ đồ thiết kế tự dựng bằng HTML ở bản trước:** Đã thay thế toàn bộ 4 sơ đồ HTML cũ và 3 hình lý thuyết Chương 1 chưa rõ nguồn bằng **9 sơ đồ mới** được vẽ và xuất bản trực tiếp qua công cụ web **Mermaid Live Editor (`https://mermaid.live/`)** và **diagrams.net (`https://app.diagrams.net/` / `https://viewer.diagrams.net/`)** ở phong cách học thuật đơn sắc (nền trắng, nét đen, Times New Roman không in đậm, Crow's Foot đúng 47 khóa ngoại). Bố trí 4 sơ đồ rộng (`Hình 2.1`, `Hình 2.2`, `Hình 2.4`, `Hình 2.5`) trên các trang **A4 ngang** riêng để bảo đảm đọc rõ khi in A4.
4. **Ảnh cấu trúc cơ sở dữ liệu ở bản trước:** Đã loại bỏ ảnh HTML tự dựng (`13_cau_truc_database_source_dw.png`) và thay bằng **2 ảnh chụp thực tế từ công cụ quản trị `phpMyAdmin`** (`13a_phpmyadmin_phone_real_source.png` và `13b_phpmyadmin_phone_real_dw.png`), cắt gọn không để lộ danh sách cơ sở dữ liệu cá nhân khác hay thông tin nhạy cảm.
5. **Lỗi hiển thị tiêu đề biểu đồ thị phần quý trong ứng dụng:** Phát hiện và khắc phục lỗi ghi đè tiêu đề biểu đồ thị phần quý thành hậu tố `· cả năm` trong `web/app.js`; chụp lại cả hai chế độ theo quý và cả năm sau khi sửa.
6. **Chú thích hình/bảng, cách diễn đạt học thuật và nguồn gốc dữ liệu:** Chuyển toàn bộ đánh số sang dạng theo chương (`Hình 1.1`–`Hình 3.17`, `Bảng 1.1`–`Bảng 3.4`, `Bảng PL.1`–`Bảng PL.4`), bổ sung dòng `Nguồn:` dưới mỗi hình/bảng, bổ sung mục riêng Chương 2 (*Khảo sát, nguồn gốc và giới hạn của dữ liệu đầu vào*), tách rõ *Tổ chức công bố* và *Đơn vị đăng tải*, loại bỏ hoàn toàn các khẳng định tuyệt đối không có cơ sở, đưa mã hash/UUID/run_id dài cùng Từ điển dữ liệu vật lý MariaDB và Danh mục 101 nguồn tham chiếu xuống **Phụ lục A, B, C**.

---

## 2. Tệp mã nguồn đã chỉnh sửa và lý do

Chỉ chỉnh sửa **1 dòng duy nhất** trong mã nguồn giao diện để khắc phục lỗi hiển thị gây hiểu nhầm đã được xác nhận (không thay đổi schema, không thay đổi nghiệp vụ ETL, không thay đổi dữ liệu workbook):

- **Tệp:** `web/app.js` (dòng 208, hàm `renderChart`).
- **Thay đổi:** Đổi `} else if (dataset === 'thi_phan') {` thành `} else if (dataset === 'thi_phan' && !lines) {`.
- **Lý do:** Trước khi sửa, nhánh `if (lines)` đặt tiêu đề `Thị phần xuất xưởng smartphone (%) · theo quý` cho dữ liệu quý, nhưng khối `else if (dataset === 'thi_phan')` ngay bên dưới vẫn chạy và ghi đè tiêu đề thành `· cả năm`, gây sai lệch ngữ nghĩa nghiêm trọng khi chụp hình đưa vào báo cáo. Sau khi sửa, chế độ quý hiển thị đúng `· theo quý` và chế độ cả năm hiển thị đúng `· cả năm`; toàn bộ kiểm thử API và trình duyệt đều đạt `PASS`.

---

## 3. Kết quả kiểm tra Excel, Source và Data Warehouse

### 3.1 Kiểm tra workbook Excel
- **SHA-256 trùng khớp giữa thư mục gốc và `data/real/raw/`:** `156CC7ABED0CBC516F8AE2205F7842E6910D191570C03D79F1C4E6B3751FA54E` (96.715 byte).
- **Tổng hợp 9 sheet:** 683 dòng không rỗng vào `staging_excel`, 466 dòng nghiệp vụ (6 sheet: `Chi_tiet_san_pham` 202, `Danh_gia_khach_hang` 204, `Thi_phan_theo_quy` 35, `Thi_phan_ca_nam` 5, `Doanh_so_TMDT` 16, `Ban_le_Viet_Nam` 4), 101 mã nguồn (`Nguon_du_lieu`, 100 URL duy nhất), 87 dòng `Tu_dien_du_lieu`, 20 dòng `Huong_dan`; 0 dòng lỗi trong workbook gốc; bảo toàn nguyên trạng toàn bộ ô `NULL`.

### 3.2 Đối chiếu thực tế `phone_real_source` và `phone_real_dw` trên MariaDB `10.4.32-MariaDB`
- **`phone_real_source`:** 15 bảng vật lý InnoDB (`utf8mb4_bin`), **25 ràng buộc khóa ngoại** (22 FK cốt lõi + 3 FK Staging/Audit tham chiếu `etl_run`).
- **`phone_real_dw`:** 11 bảng vật lý (6 Conformed Dimensions = 310 bản ghi + 5 bảng Fact = 466 bản ghi, tổng **776 bản ghi cốt lõi**) + **5 View OLAP** (`vw_gia_san_pham`, `vw_danh_gia`, `vw_thi_phan`, `vw_doanh_so_tmdt`, `vw_ban_le`), **22 ràng buộc khóa ngoại**.
- Toàn bộ các giá trị tham chiếu trong đề bài (9 sheet, 683 staging, 466 nghiệp vụ, 101 mã nguồn, 100 URL duy nhất, 6 Dim/310 dòng, 5 Fact/466 dòng, 776 bản ghi cốt lõi, 15 bảng/25 FK Source, 11 bảng/22 FK/5 View DW) đều được **đối chiếu khớp bằng truy vấn trực tiếp Excel và `information_schema` MariaDB**.

---

## 4. Đối chiếu từng khóa ngoại với sơ đồ và công cụ vẽ thực tế

### 4.1 Công cụ vẽ sơ đồ thực tế đã sử dụng
- **Mermaid Live Editor (`https://mermaid.live/view`, truy cập trực tiếp qua trình duyệt Chrome CDP):** Dùng để kiểm định cú pháp toàn bộ 9 tệp `.mmd` và kết xuất trực tiếp SVG + PNG cho 7 sơ đồ: `ch1_dw_architecture`, `ch1_etl_concept`, `ch1_olap_operations`, `architecture`, `staging_erd`, `etl_pipeline`, `olap_architecture`.
- **diagrams.net (`https://viewer.diagrams.net/`, truy cập trực tiếp qua trình duyệt Chrome CDP):** Dùng để bố trí thủ công không chồng chéo và kết xuất SVG + PNG cho 2 sơ đồ 22 khóa ngoại: `source_erd.drawio` và `galaxy_schema.drawio` (vì bố cục tự động của Mermaid với 22 đường nối dễ cắt chéo).
- **Quy tắc bảo mật:** Không gửi `.env`, mật khẩu, dữ liệu workbook hay kết quả truy vấn lên website bên ngoài; chỉ sử dụng metadata tên bảng, tên cột và khóa ngoại. Không dùng chức năng AI tạo sơ đồ hay AI Image Generation.

### 4.2 Kết quả đối chiếu 47 ràng buộc khóa ngoại (chi tiết tại `docs/report_diagrams/fk_reconciliation.md`)
- **`phone_real_source` cốt lõi (`source_erd.drawio` / `.mmd`):** Đủ **22/22 FK** (`san_pham`: 1, `gia_san_pham`: 5, `danh_gia`: 6 gồm cả `ky` bắt buộc và `ngay_danh_gia` tùy chọn 0..1, `thi_phan`: 3, `doanh_so_tmdt`: 4 gồm `thuong_hieu` tùy chọn 0..1, `ban_le`: 3).
- **`phone_real_source` Staging/Audit (`staging_erd.mmd`):** Đủ **3/3 FK** (`staging_excel`, `etl_sheet`, `etl_reject` tham chiếu bắt buộc `etl_run.run_id`).
- **`phone_real_dw` Galaxy Schema (`galaxy_schema.drawio` / `.mmd`):** Đủ **22/22 FK** (`dim_san_pham`: 1 -> `dim_thuong_hieu`; `fact_gia_san_pham`: 5; `fact_danh_gia`: 6 thể hiện rõ 2 vai trò thời gian `ky` và `ngay_danh_gia (0..1)`; `fact_thi_phan`: 3; `fact_doanh_so_tmdt`: 4 gồm `thuong_hieu (0..1)` -> `dim_thuong_hieu`; `fact_ban_le`: 3). Không vẽ FK trực tiếp từ `fact_gia_san_pham` hay `fact_danh_gia` tới `dim_thuong_hieu`.
- **Lớp View OLAP (`olap_architecture.mmd`):** Biểu diễn 5 View `vw_*` dưới dạng `<<View>>` logic với mũi tên nét đứt phụ thuộc truy vấn, không nhầm lẫn với bảng Fact vật lý hay khóa ngoại.

---

## 5. Kết quả kiểm tra 101 nguồn dữ liệu tham chiếu (`Nguon_du_lieu`)

Kiểm tra thực tế ngày 24/12/2026 trên toàn bộ **100 URL duy nhất** tương ứng **101 mã nguồn (`SRC01`–`SRC101`)**: **100/100 URL phản hồi HTTP 200**. Phân loại trạng thái xác minh trung thực (danh mục đầy đủ 101 dòng tại **Phụ lục B** của báo cáo):

| Phân loại trạng thái xác minh | Số mã nguồn | Chi tiết |
| --- | ---: | --- |
| **Đã đối chiếu được số liệu (báo cáo gốc)** | 1 | `SRC13` – Tải trực tiếp và đọc PDF báo cáo gốc *MWG YTD December 2025 Report* (khớp doanh thu TGDĐ 37,3 nghìn tỷ, ĐMX 68,4 nghìn tỷ, tăng trưởng gộp 18%, số cửa hàng 1.012 và 2.008; tài liệu gốc có lưu ý số liệu chưa kiểm toán). |
| **Nguồn thứ cấp dẫn lại (đã đối chiếu được số liệu chính trong bài viết)** | 13 | `SRC01`–`SRC12` (VnReview, Genk, Tài chính 247, TelecomLead, TechTimes, VCCI, Malaysian Wireless, Đầu tư Kinh tế Chứng khoán, StockBiz, LinkedIn VNBIS, Hội nhập Thời đại dẫn lại Canalys, Omdia, Metric) và `SRC15` (Nhịp sống Nhà đất dẫn FPT Retail 2025: 16.809 tỷ, +11%, 623 cửa hàng). |
| **Nguồn thứ cấp dẫn lại (đã truy cập nhưng chưa đối chiếu đầy đủ)** | 1 | `SRC14` (Asemconnect Vietnam dẫn thông tin FPT Retail 2024: đối chiếu được 634 cửa hàng, doanh thu 2024 giữ `NULL` trong workbook). |
| **Đã truy cập nhưng chưa đối chiếu đầy đủ (trang bán lẻ động)** | 86 | `SRC16`–`SRC101` (CellphoneS 76, FPT Shop 5, Thế Giới Di Động 4, Di Động Mỹ 1): phản hồi HTTP 200 nhưng là trang thương mại điện tử động có giá và bình luận thay đổi theo thời điểm nên không khẳng định đối chiếu đầy đủ về mốc quá khứ 22/12/2026. |
| **Không truy cập được** | 0 | Không có URL lỗi kết nối hay 404 tại thời điểm kiểm tra. |

---

## 6. Kết quả chạy ứng dụng, kiểm thử và Benchmark

1. `python run_all.py real-all` (sau khi sửa `web/app.js`) → **PASS** (mã thoát 0, `run_id = 458806fd14d9406383326ed5cba8a539`, 683 dòng staging, 776 bản ghi cốt lõi, **8/8 kiểm tra DQ PASS**, **HTTP API smoke PASS**).
2. `python -m unittest discover -v` → **10/10 PASS** trong `0.504s`.
3. `python -m tests.api_smoke --base-url http://127.0.0.1:8050` → **PASS**.
4. `node tests/browser_smoke.mjs` (Chrome Headless CDP trên `http://127.0.0.1:8050`) → **PASS**, `javascriptErrors: []`, xác nhận tiêu đề quý `· theo quý`, tiêu đề năm `· cả năm`, khoảng trống `Q4/2025`, responsive `390px` và xử lý lỗi API 503.
5. **Benchmark thực tế (`output/real/benchmark.csv`, lặp 5 lần, trung vị ms):**
   - `gia_san_pham` (35 dòng, khớp): Source `0,895 ms` | DW `0,875 ms`
   - `danh_gia` (58 dòng, khớp): Source `1,026 ms` | DW `1,003 ms`
   - `thi_phan` (40 dòng, khớp): Source `0,726 ms` | DW `0,711 ms`
   - `doanh_so_tmdt` (16 dòng, khớp): Source `0,592 ms` | DW `0,465 ms`
   - `ban_le` (4 dòng, khớp): Source `0,282 ms` | DW `0,272 ms`
   *(Báo cáo trình bày khách quan, không khẳng định DW nhanh hơn toàn diện; nêu RAM/Buffer Pool, cấu trúc JOIN tương đương và chi phí giao tiếp cục bộ dưới dạng giả thuyết kỹ thuật phù hợp.)*

---

## 7. Thống kê bố cục, kiểm định Times New Roman, không in đậm và rà soát PDF

- **Tổng số trang PDF (`BAO_CAO_DO_AN_KHO_DU_LIEU_2026_FINAL.pdf`):** **92 trang** (67 trang từ bìa đến hết Tài liệu tham khảo; 56 trang nội dung chính từ Mở đầu đến Tài liệu tham khảo; 25 trang Phụ lục A, B, C).
- **Tổng số hình ảnh & sơ đồ đánh số:** **26 hình** (`Hình 1.1`–`Hình 1.3`, `Hình 2.1`–`Hình 2.6`, `Hình 3.1`–`Hình 3.17`) + 1 logo trường VKU trang bìa.
- **Tổng số bảng biểu đánh số:** **20 bảng** (`Bảng 1.1`–`Bảng 1.2`, `Bảng 2.1`–`Bảng 2.10`, `Bảng 3.1`–`Bảng 3.4`, `Bảng PL.1`–`Bảng PL.4`).
- **Kiểm định XML toàn bộ cấu trúc DOCX (`word/document.xml`, `styles.xml`, `numbering.xml`, `header1–3.xml`, `footer1–4.xml`, `footnotes.xml`, `endnotes.xml`):**
  - **Times New Roman 100%:** **PASS** (`non_tnr = []` trên toàn bộ 12 tệp XML; không còn Arial, Calibri, Aptos, Consolas, Courier New, Cambria hay thuộc tính `*Theme`).
  - **Không còn chữ in đậm:** **PASS** (`bold = 0` trên toàn bộ 12 tệp XML, bao gồm cả trang bìa, tiêu đề chương mục, bảng, chú thích, mục lục và trường tự động sau khi cập nhật bằng Word COM).
  - **Không highlight, không chữ màu, không gạch chân, không ký tự Markdown/emoji:** **PASS** (`hl = 0`, `color = []`, `u = []`, `backticks = 0`, `** = 0`, `## = 0`, `✓ = 0`, 0 từ khóa mô phỏng cũ/khẳng định quá mức).
- **Rà soát trực quan PDF:** Đã mở và kiểm tra trực quan toàn bộ 93/93 trang của bản xuất trước khi tinh chỉnh, phát hiện và khắc phục 5 điểm bố cục nhỏ (co đường chấm trang Nhận xét GVHD về đúng 1 trang, nới độ rộng cột đầu tránh ngắt từ đơn ở Bảng 2.1/2.5/2.6/PL.4, giữ dòng nguồn Bảng 3.4 cùng trang với bảng, căn trái 2 dòng mã hash/UUID Phụ lục C, xóa `eastAsiaTheme` trên TOC), sau đó xuất lại bản 92 trang và kiểm tra xác nhận trực tiếp các trang đã chỉnh sửa (trang 4–6, 60–61, 90–92).

---

## 8. Các vấn đề còn tồn tại và nội dung cần người dùng xác nhận

1. **Mốc thời gian trên trang bìa và ngày thu thập workbook:** Trang bìa và trang *Lời cảm ơn* của bản gốc nhóm ghi *“Đà Nẵng, tháng 11 năm 2026”*, trong khi workbook dữ liệu thực (`du-lieu-ban-dien-thoai-viet-nam.xlsx`) ghi ngày tổng hợp *“22/12/2026”*. Để tôn trọng nguyên tắc bảo toàn thông tin bìa gốc và không tự ý suy đoán ngày nộp báo cáo, nhóm biên tập giữ nguyên *“tháng 11 năm 2026”* trên trang bìa và **đề nghị nhóm/giảng viên xác nhận** nếu cần đổi thành *“tháng 12 năm 2026”* cho đồng bộ với ngày dữ liệu.
2. **Đề xuất tên đề tài (tham khảo riêng, không tự sửa bìa đã phê duyệt):** Nếu được giảng viên cho phép điều chỉnh cho sát hơn với phạm vi dữ liệu công khai, có thể cân nhắc tên: *“Xây dựng Kho dữ liệu kiến trúc Galaxy Schema và Hệ thống phân tích OLAP, trực quan hóa thị trường điện thoại Việt Nam từ dữ liệu công khai”*.
3. **Giới hạn vốn có của bộ dữ liệu công khai:** Quy mô 466 bản ghi nghiệp vụ, 1 ngày chụp giá duy nhất (`22/12/2026`), khuyết `Q4/2025` thị phần quý, 14/15 nguồn vĩ mô là bài báo thứ cấp dẫn lại, 86/101 mã nguồn là trang bán lẻ động chưa thể đối chiếu toàn bộ giá quá khứ, và chưa triển khai Incremental Load hay SCD Type 2 trên dữ liệu thực.
4. **Kiểm tra trực quan bản 92 trang sau tinh chỉnh:** Bản 93 trang đã được kiểm tra 100% từng trang (1–93); sau 5 tinh chỉnh bố cục nhỏ (giảm 1 trang ở phần Nhận xét GVHD còn 92 trang), đã kiểm tra trực quan xác nhận các trang chịu tác động (trang 4–6, 60–61, 90–92).

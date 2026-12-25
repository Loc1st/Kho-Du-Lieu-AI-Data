# Kho dữ liệu thị trường điện thoại Việt Nam

Kho dùng workbook [du-lieu-ban-dien-thoai-viet-nam.xlsx](data/real/raw/du-lieu-ban-dien-thoai-viet-nam.xlsx). Dashboard MVC phân tích sản phẩm và giá niêm yết, đánh giá công khai, thị phần xuất xưởng, doanh số TMĐT và số liệu chuỗi bán lẻ.

## Chạy hệ thống

Cần Python 3.10+ và MariaDB với quyền tạo database và view, đọc và ghi bảng. Các bước đã được kiểm thử trên MariaDB 10.4.32. Dùng `.env` hiện có, hoặc tạo mới từ `.env.example` và điền `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`.

```powershell
python -m pip install -r requirements.txt
python run_all.py real-all
python web_app.py
```

Mở Dashboard ở [localhost:8050](http://localhost:8050). `real-all` tạo `phone_real_source` và `phone_real_dw`, nhập workbook, đối soát kho, đo benchmark và kiểm thử API trên cổng tạm. Chạy lại cùng workbook giữ nguyên dữ liệu nghiệp vụ, thêm nhật ký riêng cho lần nhập. Hai database mô phỏng cũ tồn tại độc lập.

| Lệnh | Kết quả |
| --- | --- |
| `python run_all.py real-etl` | Nhập workbook và xuất bản snapshot |
| `python run_all.py tests` | Đối soát Excel, Source, DW, khóa, OLAP, rollback và chạy lặp |
| `python run_all.py olap` | Đối soát và xuất 5 truy vấn OLAP |
| `python run_all.py benchmark` | Đo 5 lần cho mỗi truy vấn và ghi trung vị |
| `python -m unittest discover -v` | Chạy kiểm thử ngoại tuyến |
| `python -m tests.api_smoke` | Chạy kiểm thử HTTP với máy chủ tạm |

Kết quả CSV được ghi vào `output/real/`. Tab ETL hiển thị trạng thái từng lần nhập, số dòng và ô thiếu theo sheet, dòng lỗi, kết quả kiểm thử và benchmark. SQL Playground hỗ trợ một câu SELECT với bảng đã cho phép, thời gian tối đa 3 giây và hiển thị tối đa 500 dòng. Truy vấn mẫu nằm trong [08_real_olap_queries.sql](sql/08_real_olap_queries.sql).

## Phạm vi dữ liệu

- Giá, điểm đánh giá trên trang và lượt bán hiển thị là snapshot danh mục ngày 22/12/2026 theo workbook. Giá tính bằng VND.
- Đánh giá được ẩn danh. Ngày đánh giá tuyệt đối và giá tại thời điểm thu thập đều thiếu trong sheet đánh giá.
- Thị phần đo lượng smartphone xuất xưởng vào kênh tại Việt Nam. Bảng quý có bảy kỳ và thiếu Q4/2025. Bảng năm 2025 là kỳ riêng.
- Doanh số TMĐT và doanh thu chuỗi dùng tỷ VND. Hàng toàn sàn, theo ngành và toàn ngành có phạm vi giao nhau. Doanh thu chuỗi gồm nhiều ngành hàng.
- Dữ liệu thực gồm số liệu công khai có URL tham chiếu. Workbook chỉ có một ngày snapshot danh mục, vì vậy Dashboard thực bỏ SCD2. `python -m etl.demo_scd2` là demo riêng cho `phone_source`/`phone_dw` đã nạp dữ liệu mô phỏng. Generator và ETL mô phỏng lần lượt nằm tại `generator.generate_data` và `etl.pipeline`.

Xem [báo cáo triển khai dữ liệu thực](REAL_DATA_IMPLEMENTATION_REPORT.md) để lấy mapping, số dòng và kết quả kiểm thử.

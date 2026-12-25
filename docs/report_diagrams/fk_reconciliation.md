# Đối chiếu ràng buộc khóa ngoại (Foreign Key Reconciliation)

- Máy chủ kiểm tra: MariaDB `10.4.32-MariaDB`
- Nguồn truy vấn: `information_schema.REFERENTIAL_CONSTRAINTS`, `KEY_COLUMN_USAGE`, `COLUMNS`, `SHOW CREATE TABLE`, `SHOW CREATE VIEW`.
- Quy ước đếm: mỗi ràng buộc `CONSTRAINT_NAME` được tính là 1 khóa ngoại (khóa ngoại ghép `(thuong_hieu, mau_dien_thoai)` tính là 1 FK).

## 1. Cơ sở dữ liệu nguồn `phone_real_source` (25 khóa ngoại)

| STT | Bảng con | Tên ràng buộc | Cột FK | Bảng cha | Cột tham chiếu | Tùy chọn (NULL) | Nhóm sơ đồ |
| ---: | --- | --- | --- | --- | --- | :---: | --- |
| 1 | `ban_le` | `ban_le_ibfk_1` | `ky` | `thoi_gian` | `ky` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 2 | `ban_le` | `ban_le_ibfk_2` | `chuoi` | `chuoi` | `chuoi` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 3 | `ban_le` | `ban_le_ibfk_3` | `ma_nguon` | `nguon` | `ma_nguon` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 4 | `danh_gia` | `danh_gia_ibfk_1` | `thuong_hieu, mau_dien_thoai` | `san_pham` | `thuong_hieu, mau_dien_thoai` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 5 | `danh_gia` | `danh_gia_ibfk_2` | `ky` | `thoi_gian` | `ky` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 6 | `danh_gia` | `danh_gia_ibfk_3` | `kenh` | `kenh` | `kenh` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 7 | `danh_gia` | `danh_gia_ibfk_4` | `chuoi` | `chuoi` | `chuoi` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 8 | `danh_gia` | `danh_gia_ibfk_5` | `ngay_danh_gia` | `thoi_gian` | `ky` | Có (0..1) | Cốt lõi (`source_erd`) |
| 9 | `danh_gia` | `danh_gia_ibfk_6` | `ma_nguon` | `nguon` | `ma_nguon` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 10 | `doanh_so_tmdt` | `doanh_so_tmdt_ibfk_1` | `ky` | `thoi_gian` | `ky` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 11 | `doanh_so_tmdt` | `doanh_so_tmdt_ibfk_2` | `kenh` | `kenh` | `kenh` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 12 | `doanh_so_tmdt` | `doanh_so_tmdt_ibfk_3` | `thuong_hieu` | `thuong_hieu` | `thuong_hieu` | Có (0..1) | Cốt lõi (`source_erd`) |
| 13 | `doanh_so_tmdt` | `doanh_so_tmdt_ibfk_4` | `ma_nguon` | `nguon` | `ma_nguon` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 14 | `etl_reject` | `etl_reject_ibfk_1` | `run_id` | `etl_run` | `run_id` | Bắt buộc (1) | Staging/Audit (`staging_erd`) |
| 15 | `etl_sheet` | `etl_sheet_ibfk_1` | `run_id` | `etl_run` | `run_id` | Bắt buộc (1) | Staging/Audit (`staging_erd`) |
| 16 | `gia_san_pham` | `gia_san_pham_ibfk_1` | `thuong_hieu, mau_dien_thoai` | `san_pham` | `thuong_hieu, mau_dien_thoai` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 17 | `gia_san_pham` | `gia_san_pham_ibfk_2` | `ky` | `thoi_gian` | `ky` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 18 | `gia_san_pham` | `gia_san_pham_ibfk_3` | `kenh` | `kenh` | `kenh` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 19 | `gia_san_pham` | `gia_san_pham_ibfk_4` | `chuoi` | `chuoi` | `chuoi` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 20 | `gia_san_pham` | `gia_san_pham_ibfk_5` | `ma_nguon` | `nguon` | `ma_nguon` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 21 | `san_pham` | `san_pham_ibfk_1` | `thuong_hieu` | `thuong_hieu` | `thuong_hieu` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 22 | `staging_excel` | `staging_excel_ibfk_1` | `run_id` | `etl_run` | `run_id` | Bắt buộc (1) | Staging/Audit (`staging_erd`) |
| 23 | `thi_phan` | `thi_phan_ibfk_1` | `ky` | `thoi_gian` | `ky` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 24 | `thi_phan` | `thi_phan_ibfk_2` | `thuong_hieu` | `thuong_hieu` | `thuong_hieu` | Bắt buộc (1) | Cốt lõi (`source_erd`) |
| 25 | `thi_phan` | `thi_phan_ibfk_3` | `ma_nguon` | `nguon` | `ma_nguon` | Bắt buộc (1) | Cốt lõi (`source_erd`) |

## 2. Kho dữ liệu `phone_real_dw` (22 khóa ngoại)

| STT | Bảng con | Tên ràng buộc | Cột FK | Bảng cha | Cột tham chiếu | Tùy chọn (NULL) | Sơ đồ |
| ---: | --- | --- | --- | --- | --- | :---: | --- |
| 1 | `dim_san_pham` | `dim_san_pham_ibfk_1` | `thuong_hieu` | `dim_thuong_hieu` | `thuong_hieu` | Bắt buộc (1) | `galaxy_schema` |
| 2 | `fact_ban_le` | `fact_ban_le_ibfk_1` | `ky` | `dim_thoi_gian` | `ky` | Bắt buộc (1) | `galaxy_schema` |
| 3 | `fact_ban_le` | `fact_ban_le_ibfk_2` | `chuoi` | `dim_chuoi` | `chuoi` | Bắt buộc (1) | `galaxy_schema` |
| 4 | `fact_ban_le` | `fact_ban_le_ibfk_3` | `ma_nguon` | `dim_nguon` | `ma_nguon` | Bắt buộc (1) | `galaxy_schema` |
| 5 | `fact_danh_gia` | `fact_danh_gia_ibfk_1` | `thuong_hieu, mau_dien_thoai` | `dim_san_pham` | `thuong_hieu, mau_dien_thoai` | Bắt buộc (1) | `galaxy_schema` |
| 6 | `fact_danh_gia` | `fact_danh_gia_ibfk_2` | `ky` | `dim_thoi_gian` | `ky` | Bắt buộc (1) | `galaxy_schema` |
| 7 | `fact_danh_gia` | `fact_danh_gia_ibfk_3` | `kenh` | `dim_kenh` | `kenh` | Bắt buộc (1) | `galaxy_schema` |
| 8 | `fact_danh_gia` | `fact_danh_gia_ibfk_4` | `chuoi` | `dim_chuoi` | `chuoi` | Bắt buộc (1) | `galaxy_schema` |
| 9 | `fact_danh_gia` | `fact_danh_gia_ibfk_5` | `ngay_danh_gia` | `dim_thoi_gian` | `ky` | Có (0..1) | `galaxy_schema` |
| 10 | `fact_danh_gia` | `fact_danh_gia_ibfk_6` | `ma_nguon` | `dim_nguon` | `ma_nguon` | Bắt buộc (1) | `galaxy_schema` |
| 11 | `fact_doanh_so_tmdt` | `fact_doanh_so_tmdt_ibfk_1` | `ky` | `dim_thoi_gian` | `ky` | Bắt buộc (1) | `galaxy_schema` |
| 12 | `fact_doanh_so_tmdt` | `fact_doanh_so_tmdt_ibfk_2` | `kenh` | `dim_kenh` | `kenh` | Bắt buộc (1) | `galaxy_schema` |
| 13 | `fact_doanh_so_tmdt` | `fact_doanh_so_tmdt_ibfk_3` | `thuong_hieu` | `dim_thuong_hieu` | `thuong_hieu` | Có (0..1) | `galaxy_schema` |
| 14 | `fact_doanh_so_tmdt` | `fact_doanh_so_tmdt_ibfk_4` | `ma_nguon` | `dim_nguon` | `ma_nguon` | Bắt buộc (1) | `galaxy_schema` |
| 15 | `fact_gia_san_pham` | `fact_gia_san_pham_ibfk_1` | `thuong_hieu, mau_dien_thoai` | `dim_san_pham` | `thuong_hieu, mau_dien_thoai` | Bắt buộc (1) | `galaxy_schema` |
| 16 | `fact_gia_san_pham` | `fact_gia_san_pham_ibfk_2` | `ky` | `dim_thoi_gian` | `ky` | Bắt buộc (1) | `galaxy_schema` |
| 17 | `fact_gia_san_pham` | `fact_gia_san_pham_ibfk_3` | `kenh` | `dim_kenh` | `kenh` | Bắt buộc (1) | `galaxy_schema` |
| 18 | `fact_gia_san_pham` | `fact_gia_san_pham_ibfk_4` | `chuoi` | `dim_chuoi` | `chuoi` | Bắt buộc (1) | `galaxy_schema` |
| 19 | `fact_gia_san_pham` | `fact_gia_san_pham_ibfk_5` | `ma_nguon` | `dim_nguon` | `ma_nguon` | Bắt buộc (1) | `galaxy_schema` |
| 20 | `fact_thi_phan` | `fact_thi_phan_ibfk_1` | `ky` | `dim_thoi_gian` | `ky` | Bắt buộc (1) | `galaxy_schema` |
| 21 | `fact_thi_phan` | `fact_thi_phan_ibfk_2` | `thuong_hieu` | `dim_thuong_hieu` | `thuong_hieu` | Bắt buộc (1) | `galaxy_schema` |
| 22 | `fact_thi_phan` | `fact_thi_phan_ibfk_3` | `ma_nguon` | `dim_nguon` | `ma_nguon` | Bắt buộc (1) | `galaxy_schema` |

### Tổng hợp số FK theo bảng trong `phone_real_dw`:
- `dim_san_pham`: 1 FK
- `fact_ban_le`: 3 FK
- `fact_danh_gia`: 6 FK
- `fact_doanh_so_tmdt`: 4 FK
- `fact_gia_san_pham`: 5 FK
- `fact_thi_phan`: 3 FK
- **Tổng cộng `phone_real_dw`:** 22 FK
- **Tổng cộng `phone_real_source`:** 25 FK (22 FK cốt lõi + 3 FK Staging/Audit)
- **Tổng hai cơ sở dữ liệu:** 47 FK
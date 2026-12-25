USE phone_real_dw;

CREATE OR REPLACE VIEW vw_gia_san_pham AS
SELECT f.*, t.nam, t.quy, t.loai_ky, t.ngay_bat_dau, n.link_nguon
FROM fact_gia_san_pham f
JOIN dim_thoi_gian t ON t.ky = f.ky
JOIN dim_nguon n ON n.ma_nguon = f.ma_nguon;

CREATE OR REPLACE VIEW vw_danh_gia AS
SELECT f.*, t.nam, t.quy, t.loai_ky, t.ngay_bat_dau,
       review_day.ngay_bat_dau AS ngay_danh_gia_tuyet_doi, n.link_nguon
FROM fact_danh_gia f
JOIN dim_thoi_gian t ON t.ky = f.ky
LEFT JOIN dim_thoi_gian review_day ON review_day.ky = f.ngay_danh_gia
JOIN dim_nguon n ON n.ma_nguon = f.ma_nguon;

CREATE OR REPLACE VIEW vw_thi_phan AS
SELECT f.*, t.nam, t.quy, t.loai_ky, t.ngay_bat_dau, n.link_nguon
FROM fact_thi_phan f
JOIN dim_thoi_gian t ON t.ky = f.ky
JOIN dim_nguon n ON n.ma_nguon = f.ma_nguon;

CREATE OR REPLACE VIEW vw_doanh_so_tmdt AS
SELECT f.*, t.nam, t.quy, t.loai_ky, t.ngay_bat_dau, n.link_nguon
FROM fact_doanh_so_tmdt f
JOIN dim_thoi_gian t ON t.ky = f.ky
JOIN dim_nguon n ON n.ma_nguon = f.ma_nguon;

CREATE OR REPLACE VIEW vw_ban_le AS
SELECT f.*, t.nam, t.quy, t.loai_ky, t.ngay_bat_dau, n.link_nguon
FROM fact_ban_le f
JOIN dim_thoi_gian t ON t.ky = f.ky
JOIN dim_nguon n ON n.ma_nguon = f.ma_nguon;

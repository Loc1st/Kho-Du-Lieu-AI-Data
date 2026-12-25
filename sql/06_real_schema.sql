CREATE DATABASE IF NOT EXISTS phone_real_source CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE phone_real_source;

CREATE TABLE IF NOT EXISTS thuong_hieu (
    thuong_hieu VARCHAR(80) PRIMARY KEY
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS san_pham (
    thuong_hieu VARCHAR(80) NOT NULL,
    mau_dien_thoai VARCHAR(160) NOT NULL,
    PRIMARY KEY (thuong_hieu, mau_dien_thoai),
    FOREIGN KEY (thuong_hieu) REFERENCES thuong_hieu (thuong_hieu)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS thoi_gian (
    ky VARCHAR(32) PRIMARY KEY,
    loai_ky VARCHAR(12) NOT NULL,
    nam SMALLINT NOT NULL,
    quy TINYINT NULL,
    ngay_bat_dau DATE NOT NULL,
    ngay_ket_thuc DATE NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS kenh (
    kenh VARCHAR(160) PRIMARY KEY
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS chuoi (
    chuoi VARCHAR(160) PRIMARY KEY
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS nguon (
    ma_nguon VARCHAR(24) PRIMARY KEY,
    ten_nguon VARCHAR(255) NOT NULL,
    to_chuc VARCHAR(255) NOT NULL,
    loai_du_lieu VARCHAR(255) NOT NULL,
    pham_vi_viet_nam VARCHAR(255) NOT NULL,
    ky_du_lieu VARCHAR(100) NOT NULL,
    link_nguon VARCHAR(2048) NOT NULL,
    muc_do_tin_cay VARCHAR(80) NULL,
    han_che TEXT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS gia_san_pham (
    sku VARCHAR(48) NOT NULL,
    thuong_hieu VARCHAR(80) NOT NULL,
    mau_dien_thoai VARCHAR(160) NOT NULL,
    dong_may VARCHAR(160) NULL,
    ram_gb SMALLINT UNSIGNED NULL,
    bo_nho_gb SMALLINT UNSIGNED NULL,
    phan_khuc_gia VARCHAR(40) NOT NULL,
    gia_ban_vnd BIGINT UNSIGNED NOT NULL,
    gia_goc_vnd BIGINT UNSIGNED NULL,
    giam_gia_phan_tram DECIMAL(12,8) NULL,
    diem_danh_gia DECIMAL(4,2) NULL,
    so_luot_danh_gia BIGINT UNSIGNED NULL,
    luot_ban_hien_thi BIGINT UNSIGNED NULL,
    kenh VARCHAR(160) NOT NULL,
    chuoi VARCHAR(160) NOT NULL,
    khu_vuc VARCHAR(100) NULL,
    nguoi_ban VARCHAR(160) NOT NULL,
    ky VARCHAR(32) NOT NULL,
    ma_nguon VARCHAR(24) NOT NULL,
    ghi_chu TEXT NULL,
    sheet VARCHAR(40) NOT NULL,
    dong_excel INT UNSIGNED NOT NULL,
    PRIMARY KEY (sku, chuoi, nguoi_ban, ky),
    UNIQUE (sheet, dong_excel),
    FOREIGN KEY (thuong_hieu, mau_dien_thoai) REFERENCES san_pham (thuong_hieu, mau_dien_thoai),
    FOREIGN KEY (ky) REFERENCES thoi_gian (ky),
    FOREIGN KEY (kenh) REFERENCES kenh (kenh),
    FOREIGN KEY (chuoi) REFERENCES chuoi (chuoi),
    FOREIGN KEY (ma_nguon) REFERENCES nguon (ma_nguon)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS danh_gia (
    ma_danh_gia VARCHAR(48) PRIMARY KEY,
    customer_key_an_danh VARCHAR(48) NOT NULL,
    thuong_hieu VARCHAR(80) NOT NULL,
    mau_dien_thoai VARCHAR(160) NOT NULL,
    bien_the_da_mua VARCHAR(100) NULL,
    gia_ban_vnd_tai_thoi_diem_thu_thap BIGINT UNSIGNED NULL,
    diem_sao TINYINT UNSIGNED NULL,
    ngay_danh_gia VARCHAR(32) NULL,
    noi_dung_danh_gia TEXT NOT NULL,
    da_mua_hang_xac_thuc VARCHAR(40) NULL,
    nguoi_ban VARCHAR(160) NOT NULL,
    kenh VARCHAR(160) NOT NULL,
    chuoi VARCHAR(160) NOT NULL,
    ky VARCHAR(32) NOT NULL,
    ma_nguon VARCHAR(24) NOT NULL,
    ghi_chu TEXT NULL,
    sheet VARCHAR(40) NOT NULL,
    dong_excel INT UNSIGNED NOT NULL,
    UNIQUE (sheet, dong_excel),
    FOREIGN KEY (thuong_hieu, mau_dien_thoai) REFERENCES san_pham (thuong_hieu, mau_dien_thoai),
    FOREIGN KEY (ky) REFERENCES thoi_gian (ky),
    FOREIGN KEY (kenh) REFERENCES kenh (kenh),
    FOREIGN KEY (chuoi) REFERENCES chuoi (chuoi),
    FOREIGN KEY (ngay_danh_gia) REFERENCES thoi_gian (ky),
    FOREIGN KEY (ma_nguon) REFERENCES nguon (ma_nguon)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS thi_phan (
    ky VARCHAR(32) NOT NULL,
    thu_hang SMALLINT UNSIGNED NOT NULL,
    thuong_hieu VARCHAR(80) NOT NULL,
    thi_phan DECIMAL(12,8) NOT NULL,
    to_chuc_nguon VARCHAR(100) NOT NULL,
    pham_vi VARCHAR(255) NULL,
    ma_nguon VARCHAR(24) NOT NULL,
    ghi_chu TEXT NULL,
    sheet VARCHAR(40) NOT NULL,
    dong_excel INT UNSIGNED NOT NULL,
    PRIMARY KEY (ky, thuong_hieu, to_chuc_nguon),
    UNIQUE (sheet, dong_excel),
    FOREIGN KEY (ky) REFERENCES thoi_gian (ky),
    FOREIGN KEY (thuong_hieu) REFERENCES thuong_hieu (thuong_hieu),
    FOREIGN KEY (ma_nguon) REFERENCES nguon (ma_nguon)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS doanh_so_tmdt (
    ky VARCHAR(32) NOT NULL,
    doi_tuong VARCHAR(160) NOT NULL,
    thuong_hieu_hoac_nganh VARCHAR(160) NOT NULL,
    thuong_hieu VARCHAR(80) NULL,
    doanh_so_ty_vnd DECIMAL(20,4) NOT NULL,
    tang_truong_yoy DECIMAL(12,8) NULL,
    kenh VARCHAR(160) NOT NULL,
    to_chuc_nguon VARCHAR(100) NOT NULL,
    ma_nguon VARCHAR(24) NOT NULL,
    ghi_chu TEXT NULL,
    sheet VARCHAR(40) NOT NULL,
    dong_excel INT UNSIGNED NOT NULL,
    PRIMARY KEY (ky, doi_tuong, thuong_hieu_hoac_nganh, kenh, to_chuc_nguon),
    UNIQUE (sheet, dong_excel),
    FOREIGN KEY (ky) REFERENCES thoi_gian (ky),
    FOREIGN KEY (kenh) REFERENCES kenh (kenh),
    FOREIGN KEY (thuong_hieu) REFERENCES thuong_hieu (thuong_hieu),
    FOREIGN KEY (ma_nguon) REFERENCES nguon (ma_nguon)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS ban_le (
    ky VARCHAR(32) NOT NULL,
    doanh_nghiep VARCHAR(160) NOT NULL,
    chuoi VARCHAR(160) NOT NULL,
    doanh_thu_ty_vnd DECIMAL(20,4) NULL,
    tang_truong_yoy DECIMAL(12,8) NULL,
    so_cua_hang_cuoi_nam INT UNSIGNED NULL,
    ma_nguon VARCHAR(24) NOT NULL,
    ghi_chu TEXT NULL,
    sheet VARCHAR(40) NOT NULL,
    dong_excel INT UNSIGNED NOT NULL,
    PRIMARY KEY (ky, doanh_nghiep, chuoi),
    UNIQUE (sheet, dong_excel),
    FOREIGN KEY (ky) REFERENCES thoi_gian (ky),
    FOREIGN KEY (chuoi) REFERENCES chuoi (chuoi),
    FOREIGN KEY (ma_nguon) REFERENCES nguon (ma_nguon)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS etl_run (
    run_id CHAR(32) PRIMARY KEY,
    workbook VARCHAR(255) NOT NULL,
    workbook_sha256 CHAR(64) NOT NULL,
    trang_thai VARCHAR(16) NOT NULL,
    bat_dau TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    ket_thuc TIMESTAMP(6) NULL,
    loi TEXT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS staging_excel (
    run_id CHAR(32) NOT NULL,
    sheet VARCHAR(40) NOT NULL,
    dong_excel INT UNSIGNED NOT NULL,
    payload JSON NOT NULL,
    PRIMARY KEY (run_id, sheet, dong_excel),
    FOREIGN KEY (run_id) REFERENCES etl_run (run_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS etl_sheet (
    run_id CHAR(32) NOT NULL,
    sheet VARCHAR(40) NOT NULL,
    so_dong_staging INT UNSIGNED NOT NULL,
    so_dong_du_lieu INT UNSIGNED NOT NULL,
    so_dong_hop_le INT UNSIGNED NOT NULL,
    so_dong_loi INT UNSIGNED NOT NULL,
    null_theo_cot JSON NOT NULL,
    PRIMARY KEY (run_id, sheet),
    FOREIGN KEY (run_id) REFERENCES etl_run (run_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS etl_reject (
    run_id CHAR(32) NOT NULL,
    sheet VARCHAR(40) NOT NULL,
    dong_excel INT UNSIGNED NOT NULL,
    ly_do TEXT NOT NULL,
    PRIMARY KEY (run_id, sheet, dong_excel),
    FOREIGN KEY (run_id) REFERENCES etl_run (run_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE DATABASE IF NOT EXISTS phone_real_dw CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE phone_real_dw;

CREATE TABLE IF NOT EXISTS dim_thuong_hieu (
    thuong_hieu VARCHAR(80) PRIMARY KEY
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS dim_san_pham (
    thuong_hieu VARCHAR(80) NOT NULL,
    mau_dien_thoai VARCHAR(160) NOT NULL,
    PRIMARY KEY (thuong_hieu, mau_dien_thoai),
    FOREIGN KEY (thuong_hieu) REFERENCES dim_thuong_hieu (thuong_hieu)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS dim_thoi_gian (
    ky VARCHAR(32) PRIMARY KEY,
    loai_ky VARCHAR(12) NOT NULL,
    nam SMALLINT NOT NULL,
    quy TINYINT NULL,
    ngay_bat_dau DATE NOT NULL,
    ngay_ket_thuc DATE NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS dim_kenh (
    kenh VARCHAR(160) PRIMARY KEY
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS dim_chuoi (
    chuoi VARCHAR(160) PRIMARY KEY
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS dim_nguon (
    ma_nguon VARCHAR(24) PRIMARY KEY,
    ten_nguon VARCHAR(255) NOT NULL,
    to_chuc VARCHAR(255) NOT NULL,
    loai_du_lieu VARCHAR(255) NOT NULL,
    pham_vi_viet_nam VARCHAR(255) NOT NULL,
    ky_du_lieu VARCHAR(100) NOT NULL,
    link_nguon VARCHAR(2048) NOT NULL,
    muc_do_tin_cay VARCHAR(80) NULL,
    han_che TEXT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS fact_gia_san_pham (
    sku VARCHAR(48) NOT NULL,
    thuong_hieu VARCHAR(80) NOT NULL,
    mau_dien_thoai VARCHAR(160) NOT NULL,
    dong_may VARCHAR(160) NULL,
    ram_gb SMALLINT UNSIGNED NULL,
    bo_nho_gb SMALLINT UNSIGNED NULL,
    phan_khuc_gia VARCHAR(40) NOT NULL,
    gia_ban_vnd BIGINT UNSIGNED NOT NULL,
    gia_goc_vnd BIGINT UNSIGNED NULL,
    giam_gia_phan_tram DECIMAL(12,8) NULL,
    diem_danh_gia DECIMAL(4,2) NULL,
    so_luot_danh_gia BIGINT UNSIGNED NULL,
    luot_ban_hien_thi BIGINT UNSIGNED NULL,
    kenh VARCHAR(160) NOT NULL,
    chuoi VARCHAR(160) NOT NULL,
    khu_vuc VARCHAR(100) NULL,
    nguoi_ban VARCHAR(160) NOT NULL,
    ky VARCHAR(32) NOT NULL,
    ma_nguon VARCHAR(24) NOT NULL,
    ghi_chu TEXT NULL,
    sheet VARCHAR(40) NOT NULL,
    dong_excel INT UNSIGNED NOT NULL,
    PRIMARY KEY (sku, chuoi, nguoi_ban, ky),
    UNIQUE (sheet, dong_excel),
    FOREIGN KEY (thuong_hieu, mau_dien_thoai) REFERENCES dim_san_pham (thuong_hieu, mau_dien_thoai),
    FOREIGN KEY (ky) REFERENCES dim_thoi_gian (ky),
    FOREIGN KEY (kenh) REFERENCES dim_kenh (kenh),
    FOREIGN KEY (chuoi) REFERENCES dim_chuoi (chuoi),
    FOREIGN KEY (ma_nguon) REFERENCES dim_nguon (ma_nguon)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS fact_danh_gia (
    ma_danh_gia VARCHAR(48) PRIMARY KEY,
    customer_key_an_danh VARCHAR(48) NOT NULL,
    thuong_hieu VARCHAR(80) NOT NULL,
    mau_dien_thoai VARCHAR(160) NOT NULL,
    bien_the_da_mua VARCHAR(100) NULL,
    gia_ban_vnd_tai_thoi_diem_thu_thap BIGINT UNSIGNED NULL,
    diem_sao TINYINT UNSIGNED NULL,
    ngay_danh_gia VARCHAR(32) NULL,
    noi_dung_danh_gia TEXT NOT NULL,
    da_mua_hang_xac_thuc VARCHAR(40) NULL,
    nguoi_ban VARCHAR(160) NOT NULL,
    kenh VARCHAR(160) NOT NULL,
    chuoi VARCHAR(160) NOT NULL,
    ky VARCHAR(32) NOT NULL,
    ma_nguon VARCHAR(24) NOT NULL,
    ghi_chu TEXT NULL,
    sheet VARCHAR(40) NOT NULL,
    dong_excel INT UNSIGNED NOT NULL,
    UNIQUE (sheet, dong_excel),
    FOREIGN KEY (thuong_hieu, mau_dien_thoai) REFERENCES dim_san_pham (thuong_hieu, mau_dien_thoai),
    FOREIGN KEY (ky) REFERENCES dim_thoi_gian (ky),
    FOREIGN KEY (kenh) REFERENCES dim_kenh (kenh),
    FOREIGN KEY (chuoi) REFERENCES dim_chuoi (chuoi),
    FOREIGN KEY (ngay_danh_gia) REFERENCES dim_thoi_gian (ky),
    FOREIGN KEY (ma_nguon) REFERENCES dim_nguon (ma_nguon)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS fact_thi_phan (
    ky VARCHAR(32) NOT NULL,
    thu_hang SMALLINT UNSIGNED NOT NULL,
    thuong_hieu VARCHAR(80) NOT NULL,
    thi_phan DECIMAL(12,8) NOT NULL,
    to_chuc_nguon VARCHAR(100) NOT NULL,
    pham_vi VARCHAR(255) NULL,
    ma_nguon VARCHAR(24) NOT NULL,
    ghi_chu TEXT NULL,
    sheet VARCHAR(40) NOT NULL,
    dong_excel INT UNSIGNED NOT NULL,
    PRIMARY KEY (ky, thuong_hieu, to_chuc_nguon),
    UNIQUE (sheet, dong_excel),
    FOREIGN KEY (ky) REFERENCES dim_thoi_gian (ky),
    FOREIGN KEY (thuong_hieu) REFERENCES dim_thuong_hieu (thuong_hieu),
    FOREIGN KEY (ma_nguon) REFERENCES dim_nguon (ma_nguon)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS fact_doanh_so_tmdt (
    ky VARCHAR(32) NOT NULL,
    doi_tuong VARCHAR(160) NOT NULL,
    thuong_hieu_hoac_nganh VARCHAR(160) NOT NULL,
    thuong_hieu VARCHAR(80) NULL,
    doanh_so_ty_vnd DECIMAL(20,4) NOT NULL,
    tang_truong_yoy DECIMAL(12,8) NULL,
    kenh VARCHAR(160) NOT NULL,
    to_chuc_nguon VARCHAR(100) NOT NULL,
    ma_nguon VARCHAR(24) NOT NULL,
    ghi_chu TEXT NULL,
    sheet VARCHAR(40) NOT NULL,
    dong_excel INT UNSIGNED NOT NULL,
    PRIMARY KEY (ky, doi_tuong, thuong_hieu_hoac_nganh, kenh, to_chuc_nguon),
    UNIQUE (sheet, dong_excel),
    FOREIGN KEY (ky) REFERENCES dim_thoi_gian (ky),
    FOREIGN KEY (kenh) REFERENCES dim_kenh (kenh),
    FOREIGN KEY (thuong_hieu) REFERENCES dim_thuong_hieu (thuong_hieu),
    FOREIGN KEY (ma_nguon) REFERENCES dim_nguon (ma_nguon)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS fact_ban_le (
    ky VARCHAR(32) NOT NULL,
    doanh_nghiep VARCHAR(160) NOT NULL,
    chuoi VARCHAR(160) NOT NULL,
    doanh_thu_ty_vnd DECIMAL(20,4) NULL,
    tang_truong_yoy DECIMAL(12,8) NULL,
    so_cua_hang_cuoi_nam INT UNSIGNED NULL,
    ma_nguon VARCHAR(24) NOT NULL,
    ghi_chu TEXT NULL,
    sheet VARCHAR(40) NOT NULL,
    dong_excel INT UNSIGNED NOT NULL,
    PRIMARY KEY (ky, doanh_nghiep, chuoi),
    UNIQUE (sheet, dong_excel),
    FOREIGN KEY (ky) REFERENCES dim_thoi_gian (ky),
    FOREIGN KEY (chuoi) REFERENCES dim_chuoi (chuoi),
    FOREIGN KEY (ma_nguon) REFERENCES dim_nguon (ma_nguon)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

USE phone_real_dw;

-- Giá niêm yết. Tổng hợp theo ngày, hãng và phân khúc.
SELECT ky, thuong_hieu, phan_khuc_gia, COUNT(*) AS so_niem_yet,
       ROUND(AVG(gia_ban_vnd), 0) AS gia_tb_vnd
FROM vw_gia_san_pham
GROUP BY ky, thuong_hieu, phan_khuc_gia
ORDER BY ky, thuong_hieu, phan_khuc_gia;

-- Đánh giá. Phân biệt tổng số đánh giá và số có sao.
SELECT thuong_hieu, mau_dien_thoai, COUNT(*) AS so_danh_gia,
       COUNT(diem_sao) AS so_co_sao, ROUND(AVG(diem_sao), 2) AS sao_tb
FROM vw_danh_gia
GROUP BY thuong_hieu, mau_dien_thoai
ORDER BY so_danh_gia DESC, thuong_hieu, mau_dien_thoai;

-- Thị phần sell-in. Giữ tách quý và năm, theo tổ chức công bố.
SELECT ky, loai_ky, to_chuc_nguon, thu_hang, thuong_hieu, thi_phan, link_nguon
FROM vw_thi_phan
ORDER BY loai_ky, nam, quy, to_chuc_nguon, thu_hang;

-- Doanh số TMĐT theo phạm vi đã công bố. Không cộng các phạm vi/kỳ giao nhau.
SELECT ky, doi_tuong, thuong_hieu_hoac_nganh, kenh, doanh_so_ty_vnd,
       tang_truong_yoy, link_nguon
FROM vw_doanh_so_tmdt
ORDER BY ngay_bat_dau, ky, doi_tuong, thuong_hieu_hoac_nganh;

-- Doanh thu toàn chuỗi và số cửa hàng cuối năm.
SELECT nam, doanh_nghiep, chuoi, doanh_thu_ty_vnd, so_cua_hang_cuoi_nam, link_nguon
FROM vw_ban_le
ORDER BY nam, doanh_nghiep, chuoi;

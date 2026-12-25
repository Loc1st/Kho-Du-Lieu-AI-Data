"""Slice each fact at its own grain and roll up compatible measures."""
from sqlalchemy import text

from mvc.models.base import dw_engine

FILTERS = {
    "gia_san_pham": ("ky", "thuong_hieu", "mau_dien_thoai", "chuoi", "phan_khuc_gia", "khu_vuc"),
    "danh_gia": ("ky", "thuong_hieu", "mau_dien_thoai", "chuoi", "da_mua_hang_xac_thuc"),
    "thi_phan": ("loai_ky", "nam", "ky", "thuong_hieu", "to_chuc_nguon"),
    "doanh_so_tmdt": ("loai_ky", "ky", "doi_tuong", "thuong_hieu_hoac_nganh"),
    "ban_le": ("nam", "doanh_nghiep", "chuoi"),
}
DATASET_ORDERS = {
    "gia_san_pham": "ky DESC, thuong_hieu, mau_dien_thoai, chuoi, nguoi_ban, sku",
    "danh_gia": "ky DESC, ma_danh_gia",
    "thi_phan": "loai_ky, ngay_bat_dau, ky, to_chuc_nguon, thu_hang, thuong_hieu",
    "doanh_so_tmdt": "ngay_bat_dau, ky, doi_tuong, doanh_so_ty_vnd DESC, thuong_hieu_hoac_nganh",
    "ban_le": "nam DESC, doanh_nghiep, chuoi",
}
TOTALS = {
    "gia_san_pham": """
        COUNT(*) AS so_niem_yet, COUNT(DISTINCT thuong_hieu) AS so_thuong_hieu,
        COUNT(DISTINCT thuong_hieu, mau_dien_thoai) AS so_mau,
        MIN(gia_ban_vnd) AS gia_thap_nhat, MAX(gia_ban_vnd) AS gia_cao_nhat
    """,
    "danh_gia": """
        COUNT(*) AS so_danh_gia, COUNT(diem_sao) AS so_co_sao,
        ROUND(AVG(diem_sao), 2) AS sao_tb
    """,
    "thi_phan": "COUNT(*) AS so_quan_sat, COUNT(DISTINCT ky) AS so_ky",
    "doanh_so_tmdt": "COUNT(*) AS so_quan_sat, COUNT(DISTINCT doi_tuong) AS so_pham_vi",
    "ban_le": """
        COUNT(*) AS so_quan_sat, COUNT(DISTINCT chuoi) AS so_chuoi,
        COUNT(doanh_thu_ty_vnd) AS so_co_doanh_thu
    """,
}
ROLLUPS = {
    "gia_san_pham": (
        "ky, thuong_hieu",
        "COUNT(*) AS so_niem_yet, ROUND(AVG(gia_ban_vnd), 0) AS gia_tb_vnd",
    ),
    "danh_gia": (
        "ky, thuong_hieu",
        "COUNT(*) AS so_danh_gia, COUNT(diem_sao) AS so_co_sao, ROUND(AVG(diem_sao), 2) AS sao_tb",
    ),
}


def build_filters(filters):
    dataset = filters.get("dataset", "gia_san_pham")
    if dataset not in FILTERS:
        raise ValueError("Không có nhóm dữ liệu này")
    params = {}
    clauses = []
    for key, value in filters.items():
        if key == "dataset":
            continue
        if key not in FILTERS[dataset] or not isinstance(value, str) or len(value) > 200:
            raise ValueError(f"Bộ lọc không hợp lệ: {key}")
        if key == "nam":
            try:
                value = int(value)
            except ValueError:
                raise ValueError("Năm phải là số nguyên") from None
            if not 1900 <= value <= 9999:
                raise ValueError("Năm ngoài phạm vi")
        clauses.append(f"{key} = :{key}")
        params[key] = value
    return dataset, (" WHERE " + " AND ".join(clauses) if clauses else ""), params


def get_filter_options():
    with dw_engine.connect() as conn:
        return {
            dataset: {
                key: conn.execute(text(
                    f"SELECT DISTINCT {key} FROM vw_{dataset} WHERE {key} IS NOT NULL ORDER BY {key}"
                )).scalars().all()
                for key in fields
            }
            for dataset, fields in FILTERS.items()
        }


def get_overview_data(filters):
    dataset, where, params = build_filters(filters)
    view = f"vw_{dataset}"
    with dw_engine.connect() as conn:
        summary = conn.execute(text(f"SELECT {TOTALS[dataset]} FROM {view}{where}"), params).mappings().one()
        rows = conn.execute(text(
            f"SELECT * FROM {view}{where} ORDER BY {DATASET_ORDERS[dataset]}"
        ), params).mappings()
        details = [dict(row) for row in rows]
        rollup = []
        if dataset in ROLLUPS:
            group, metrics = ROLLUPS[dataset]
            rollup = [dict(row) for row in conn.execute(text(
                f"SELECT {group}, {metrics} FROM {view}{where} GROUP BY {group} ORDER BY {group}"
            ), params).mappings()]
    return {"dataset": dataset, "summary": dict(summary), "rows": details, "rollup": rollup}

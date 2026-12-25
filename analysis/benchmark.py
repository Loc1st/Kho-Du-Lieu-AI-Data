"""Compare equivalent business queries between the real source and DW."""
from __future__ import annotations

import csv
from statistics import median
from time import perf_counter

from sqlalchemy import text

from common.db import OUTPUT_DIR, REAL_DW_DB, REAL_SOURCE_DB, get_engine

REAL_OUTPUT = OUTPUT_DIR / "real"

# Both sides use identical projections and grouping. Engine and network time are included.
QUERIES = {
    "gia_san_pham": """
        SELECT f.ky, f.thuong_hieu, f.phan_khuc_gia, COUNT(*) AS so_niem_yet,
               MIN(f.gia_ban_vnd) AS gia_min_vnd, ROUND(AVG(f.gia_ban_vnd), 0) AS gia_tb_vnd
        FROM {table} f
        GROUP BY f.ky, f.thuong_hieu, f.phan_khuc_gia
        ORDER BY f.ky, f.thuong_hieu, f.phan_khuc_gia
    """,
    "danh_gia": """
        SELECT f.ky, f.thuong_hieu, f.mau_dien_thoai, COUNT(*) AS so_danh_gia,
               COUNT(f.diem_sao) AS so_co_sao, ROUND(AVG(f.diem_sao), 2) AS sao_tb
        FROM {table} f
        GROUP BY f.ky, f.thuong_hieu, f.mau_dien_thoai
        ORDER BY f.ky, f.thuong_hieu, f.mau_dien_thoai
    """,
    "thi_phan": """
        SELECT f.ky, t.loai_ky, f.to_chuc_nguon, f.thuong_hieu, f.thu_hang, f.thi_phan
        FROM {table} f JOIN {period} t ON t.ky = f.ky
        ORDER BY t.loai_ky, t.ngay_bat_dau, f.to_chuc_nguon, f.thu_hang, f.thuong_hieu
    """,
    "doanh_so_tmdt": """
        SELECT f.ky, f.doi_tuong, f.thuong_hieu_hoac_nganh, f.kenh, f.to_chuc_nguon,
               f.doanh_so_ty_vnd, f.tang_truong_yoy
        FROM {table} f
        ORDER BY f.ky, f.doi_tuong, f.thuong_hieu_hoac_nganh, f.kenh, f.to_chuc_nguon
    """,
    "ban_le": """
        SELECT f.ky, f.doanh_nghiep, f.chuoi, f.doanh_thu_ty_vnd, f.so_cua_hang_cuoi_nam
        FROM {table} f
        ORDER BY f.ky, f.doanh_nghiep, f.chuoi
    """,
}


def csv_report(name, rows):
    REAL_OUTPUT.mkdir(parents=True, exist_ok=True)
    with (REAL_OUTPUT / name).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def statements(name):
    sql = QUERIES[name]
    return (
        text(sql.format(table=f"{REAL_SOURCE_DB}.{name}", period=f"{REAL_SOURCE_DB}.thoi_gian")),
        text(sql.format(table=f"{REAL_DW_DB}.fact_{name}", period=f"{REAL_DW_DB}.dim_thoi_gian")),
    )


def measure(conn, statement):
    start = perf_counter()
    rows = conn.execute(statement).fetchall()
    return rows, (perf_counter() - start) * 1000


def compare_olap(conn, repeats=1, export=False):
    results = []
    for name in QUERIES:
        src, dw = statements(name)
        src_ms, dw_ms = [], []
        equal = True
        for _ in range(repeats):
            source_rows, source_time = measure(conn, src)
            dw_rows, dw_time = measure(conn, dw)
            equal = equal and source_rows == dw_rows
            src_ms.append(source_time)
            dw_ms.append(dw_time)
        if export and equal:
            columns = list(conn.execute(dw).keys())
            csv_report(f"olap_{name}.csv", [dict(zip(columns, row)) for row in dw_rows])
        results.append({
            "truy_van": name, "dong_source": len(source_rows), "dong_dw": len(dw_rows),
            "bang_nhau": equal, "lap": repeats,
            "source_ms": round(median(src_ms), 3), "dw_ms": round(median(dw_ms), 3),
        })
    return results


def run_benchmark(repeats=5):
    engine = get_engine()
    try:
        with engine.connect() as conn:
            rows = compare_olap(conn, repeats=repeats, export=True)
        csv_report("benchmark.csv", rows)
        return rows
    finally:
        engine.dispose()

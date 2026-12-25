"""Live HTTP regression suite against the real Dashboard server."""
import argparse
import json
from contextlib import contextmanager
from decimal import Decimal
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import ProxyHandler, Request, build_opener

from sqlalchemy import text

from common.db import REAL_DW_DB, REAL_SOURCE_DB, get_engine
from mvc.controllers.router import MvcRouter
from tests.run_dq_tests import require

SAMPLE_SHA256 = "156cc7abed0cbc516f8ae2205f7842e6910d191570c03d79f1c4e6b3751fa54e"
SOURCE_COLUMNS = {
    "gia_san_pham": ("thuong_hieu", "chuoi", "gia_ban_vnd", "gia_goc_vnd", "giam_gia_phan_tram"),
    "danh_gia": ("diem_sao", "ngay_danh_gia"),
    "thi_phan": ("thi_phan", "to_chuc_nguon", "pham_vi"),
    "doanh_so_tmdt": ("doi_tuong", "thuong_hieu", "doanh_so_ty_vnd", "tang_truong_yoy"),
    "ban_le": ("chuoi", "doanh_thu_ty_vnd", "so_cua_hang_cuoi_nam"),
}


def source_expectations():
    engine = get_engine(REAL_SOURCE_DB)
    try:
        with engine.connect() as conn:
            rows = {}
            for dataset, columns in SOURCE_COLUMNS.items():
                fields = ", ".join(f"f.{field}" for field in columns)
                result = conn.execute(text(f"""
                    SELECT f.sheet, f.dong_excel, f.ky, t.nam, t.loai_ky, n.link_nguon, {fields}
                    FROM {dataset} f JOIN thoi_gian t ON t.ky = f.ky
                    JOIN nguon n ON n.ma_nguon = f.ma_nguon
                    ORDER BY f.sheet, f.dong_excel
                """))
                rows[dataset] = [
                    {key: float(value) if isinstance(value, Decimal) else value for key, value in row.items()}
                    for row in result.mappings()
                ]
            workbook_hash = conn.execute(text("""
                SELECT workbook_sha256 FROM etl_run WHERE trang_thai='success'
                ORDER BY ket_thuc DESC, bat_dau DESC LIMIT 1
            """)).scalar()
            audit = conn.execute(text("""
                SELECT r.run_id,
                       (SELECT COUNT(*) FROM etl_sheet s WHERE s.run_id=r.run_id) AS sheets,
                       (SELECT COUNT(*) FROM etl_reject e WHERE e.run_id=r.run_id) AS rejects
                FROM etl_run r ORDER BY bat_dau DESC LIMIT 20
            """)).mappings().all()
            staging = conn.execute(text("SELECT COUNT(*) FROM staging_excel")).scalar_one()
            return rows, workbook_hash, audit, staging
    finally:
        engine.dispose()


def compare_rows(actual, expected, dataset):
    require(len(actual) == len(expected), f"Sai số dòng API {dataset}: {len(actual)} ≠ {len(expected)}")
    by_line = {(row["sheet"], row["dong_excel"]): row for row in actual}
    for row in expected:
        key = row["sheet"], row["dong_excel"]
        received = by_line.pop(key, None)
        require(received is not None and row == {field: received[field] for field in row},
                f"Sai nội dung API {dataset}, {key[0]}!{key[1]}")


def check_sample_regression(results, overview):
    counts = {name: len(result["rows"]) for name, result in results.items()}
    require(counts == {"gia_san_pham": 202, "danh_gia": 204, "thi_phan": 40, "doanh_so_tmdt": 16, "ban_le": 4},
            "Số dòng workbook mẫu đã thay đổi")
    listings = results["gia_san_pham"]["rows"]
    require(sum(r["thuong_hieu"] == "Apple" for r in listings) == 66, "Workbook mẫu sai số dòng giá Apple")
    apple_chain = [r for r in listings if r["thuong_hieu"] == "Apple" and r["chuoi"] == "CellphoneS"]
    filtered = overview(dataset="gia_san_pham", thuong_hieu="Apple", chuoi="CellphoneS")["rows"]
    require(apple_chain and filtered == apple_chain, "Workbook mẫu sai bộ lọc Apple và CellphoneS")
    reviews = results["danh_gia"]
    require(reviews["summary"]["so_co_sao"] == 200 and all(r["ngay_danh_gia"] is None for r in reviews["rows"]),
            "Workbook mẫu mất NULL đánh giá")
    shares = results["thi_phan"]["rows"]
    require(sum(r["loai_ky"] == "Quý" for r in shares) == 35 and sum(r["loai_ky"] == "Năm" for r in shares) == 5,
            "Workbook mẫu gộp sai năm/quý")
    require(not overview(dataset="thi_phan", ky="Q4/2025")["rows"], "Workbook mẫu có dữ liệu giả cho Q4/2025")
    totals = [r for r in results["doanh_so_tmdt"]["rows"] if r["doi_tuong"] == "Toàn ngành"]
    require(len(totals) == 2 and all(r["thuong_hieu"] is None for r in totals), "Workbook mẫu gộp sai phạm vi TMĐT")
    retail = [r for r in results["ban_le"]["rows"] if r["nam"] == 2024]
    require(len(retail) == 1 and retail[0]["doanh_thu_ty_vnd"] is None, "Workbook mẫu mất NULL doanh thu")


@contextmanager
def temporary_server():
    with ThreadingHTTPServer(("127.0.0.1", 0), MvcRouter) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def check_http(base_url):
    opener = build_opener(ProxyHandler({}))

    def request(path, payload=None, expected=200):
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        req = Request(base_url + path, data=body, headers={"Content-Type": "application/json"})
        try:
            response = opener.open(req, timeout=30)
        except HTTPError as exc:
            response = exc
        with response:
            contents = response.read()
            require(response.status == expected, f"{path}: HTTP {response.status} ({contents[:200]!r})")
            if response.headers.get_content_type() == "application/json":
                return json.loads(contents)
            return contents

    def overview(**params):
        return request("/api/overview?" + urlencode(params))

    source, workbook_hash, audit, staging_count = source_expectations()
    is_sample = workbook_hash == SAMPLE_SHA256
    require(all(len(request(path)) > 100 for path in ("/", "/app.js", "/vendor/chart.umd.min.js")), "Thiếu tài nguyên")
    filters = request("/api/filters")
    require(set(filters) == set(source), "Thiếu bộ lọc")
    results = {}
    for dataset, expected_rows in source.items():
        result = overview(dataset=dataset)
        require(result["dataset"] == dataset, f"Sai nhóm dữ liệu {dataset}")
        compare_rows(result["rows"], expected_rows, dataset)
        results[dataset] = result
    first_price = source["gia_san_pham"][0]
    brand, chain = first_price["thuong_hieu"], first_price["chuoi"]
    prices = overview(dataset="gia_san_pham", thuong_hieu=brand, chuoi=chain)
    compare_rows(prices["rows"], [r for r in source["gia_san_pham"] if r["thuong_hieu"] == brand and r["chuoi"] == chain],
                 "bộ lọc hãng và chuỗi")
    scored = sum(r["diem_sao"] is not None for r in source["danh_gia"])
    require(results["danh_gia"]["summary"]["so_co_sao"] == scored, "Sai số đánh giá có sao")
    for kind in ("Quý", "Năm"):
        compare_rows(overview(dataset="thi_phan", loai_ky=kind)["rows"],
                     [r for r in source["thi_phan"] if r["loai_ky"] == kind], f"thị phần {kind}")
    compare_rows(overview(dataset="doanh_so_tmdt", doi_tuong="Toàn ngành")["rows"],
                 [r for r in source["doanh_so_tmdt"] if r["doi_tuong"] == "Toàn ngành"], "TMĐT toàn ngành")
    year = source["ban_le"][0]["nam"]
    compare_rows(overview(dataset="ban_le", nam=year)["rows"], [r for r in source["ban_le"] if r["nam"] == year],
                 "bán lẻ theo năm")
    if is_sample:
        check_sample_regression(results, overview)
    etl = request("/api/etl")
    require(audit and etl["run_id"] == audit[0]["run_id"] and len(etl["quality"]) == audit[0]["sheets"],
            "Thiếu audit ETL")
    rejected = next((row for row in audit if row["rejects"]), None)
    if rejected:
        run = request("/api/etl?" + urlencode({"run_id": rejected["run_id"]}))
        require(len(run["rejects"]) == min(100, rejected["rejects"]), "Thiếu nhật ký reject")
    apple_prefix = sum(r["thuong_hieu"].startswith("App") for r in source["gia_san_pham"])
    for db, table in ((REAL_SOURCE_DB, "gia_san_pham"), (REAL_DW_DB, "fact_gia_san_pham")):
        sql = f"SELECT COUNT(*) n FROM {table} WHERE thuong_hieu LIKE 'App%'"
        require(request("/api/sql", {"database": db, "sql": sql})["rows"] == [{"n": apple_prefix}],
                "Sai kết quả SQL Playground")
    result = request("/api/sql", {"sql": "SELECT * FROM staging_excel", "database": REAL_SOURCE_DB})
    require(len(result["rows"]) == min(500, staging_count) and result["truncated"] == (staging_count > 500),
            "Sai giới hạn SQL Playground")
    request("/api/sql", {"sql": "DELETE FROM fact_gia_san_pham"}, expected=400)
    request("/api/overview?dataset=ban_le&nam=xyz", expected=400)
    request("/api/store", expected=404)
    tests = request("/api/run_tests", {})["tests"]
    # Excel reconciliation uses the shipped workbook. The other DQ checks apply to any published snapshot.
    applicable = [row for row in tests if is_sample or row["kiem_tra"] != "Excel, NULL, provenance và staging"]
    require(bool(applicable) and all(row["trang_thai"] == "PASS" for row in applicable), f"DQ API: {tests}")


def run_smoke(base_url=None):
    try:
        if base_url:
            check_http(base_url)
        else:
            with temporary_server() as url:
                check_http(url)
    except Exception as exc:
        print("FAIL HTTP API:", exc)
        return False
    print("PASS HTTP API – Dashboard, 5 fact, lọc/NULL, ETL/DQ và SQL Playground")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", help="Ví dụ http://127.0.0.1:8050")
    raise SystemExit(int(not run_smoke(parser.parse_args().base_url)))

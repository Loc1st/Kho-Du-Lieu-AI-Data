"""Live workbook, relational integrity, idempotency and OLAP checks."""
from collections import Counter
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
import json
from unittest.mock import patch

from openpyxl import load_workbook
from sqlalchemy import text

from analysis.benchmark import compare_olap, csv_report
from common.db import REAL_DW_DB as DW, REAL_SOURCE_DB as SOURCE, get_engine
from etl.real_pipeline import WORKBOOK, load_workbook_snapshot, pipeline_connection, publish, run_real_etl
from etl.real_workbook import BUSINESS_KEYS, DIMENSIONS, FACTS, LISTINGS, YEARS, WorkbookTransform

EXCEL_FACTS = {
    "Chi_tiet_san_pham": ("gia_san_pham", {
        "sku": "sku", "ram_gb": "ram_gb", "bo_nho_gb": "bo_nho_gb", "gia_ban_vnd": "gia_ban_vnd",
        "gia_goc_vnd": "gia_goc_vnd", "giam_gia_phan_tram": "giam_gia_phan_tram",
        "diem_danh_gia": "diem_danh_gia", "luot_ban_hien_thi": "luot_ban_hien_thi",
        "so_luot_danh_gia": "so_luot_danh_gia", "khu_vuc": "khu_vuc", "ngay_thu_thap": "ky",
        "link_san_pham_hoac_danh_muc": "link_nguon",
    }),
    "Danh_gia_khach_hang": ("danh_gia", {
        "ma_danh_gia": "ma_danh_gia", "customer_key_an_danh": "customer_key_an_danh",
        "diem_sao": "diem_sao", "ngay_danh_gia": "ngay_danh_gia_tuyet_doi",
        "gia_ban_vnd_tai_thoi_diem_thu_thap": "gia_ban_vnd_tai_thoi_diem_thu_thap",
        "bien_the_da_mua": "bien_the_da_mua", "link_san_pham": "link_nguon",
    }),
    "Thi_phan_theo_quy": ("thi_phan", {
        "nam": "nam", "quy": "quy", "ky": "ky", "thi_phan": "thi_phan", "thu_hang": "thu_hang",
        "to_chuc_nguon": "to_chuc_nguon", "link_nguon": "link_nguon",
    }),
    "Thi_phan_ca_nam": ("thi_phan", {
        "nam": "nam", "thi_phan": "thi_phan", "thu_hang": "thu_hang",
        "to_chuc_nguon": "to_chuc_nguon", "link_nguon": "link_nguon",
    }),
    "Doanh_so_TMDT": ("doanh_so_tmdt", {
        "ky": "ky", "loai_ky": "loai_ky", "doi_tuong": "doi_tuong", "kenh": "kenh",
        "doanh_so_ty_vnd": "doanh_so_ty_vnd", "tang_truong_yoy": "tang_truong_yoy", "link_nguon": "link_nguon",
    }),
    "Ban_le_Viet_Nam": ("ban_le", {
        "nam": "nam", "chuoi": "chuoi", "doanh_nghiep": "doanh_nghiep", "doanh_thu_ty_vnd": "doanh_thu_ty_vnd",
        "tang_truong_yoy": "tang_truong_yoy", "so_cua_hang_cuoi_nam": "so_cua_hang_cuoi_nam",
        "link_nguon": "link_nguon",
    }),
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def snapshot(conn, database, prefix):
    tables = {}
    for table in (*DIMENSIONS, *FACTS):
        kind = "dim" if table in DIMENSIONS else "fact"
        qualified = f"{database}.{kind}_{table}" if prefix else f"{database}.{table}"
        tables[table] = set(conn.execute(text(f"SELECT * FROM {qualified}")).tuples())
    return tables


def same_rows(conn):
    src, dw = snapshot(conn, SOURCE, False), snapshot(conn, DW, True)
    differences = [t for t in src if src[t] != dw[t]]
    require(not differences, f"Khác toàn bộ bản ghi tại {differences}")
    return f"{len(src)} bảng, {sum(map(len, src.values()))} bản ghi"


def comparable(value):
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, float):
        return Decimal(str(value))
    return value.strip() if isinstance(value, str) else value


def workbook_reconciliation(conn):
    contents = WORKBOOK.read_bytes()
    book = load_workbook(BytesIO(contents), read_only=True, data_only=True)
    counts = Counter()
    try:
        for sheet, (fact, mapping) in EXCEL_FACTS.items():
            result = conn.execute(text(f"SELECT * FROM {DW}.vw_{fact} WHERE sheet=:sheet"), {"sheet": sheet})
            actual = {row["dong_excel"]: row for row in result.mappings()}
            values = iter(book[sheet].values)
            headers = [str(col).lower() for col in next(values)]
            for number, data in enumerate(values, start=2):
                if data[0] is None or (sheet == "Thi_phan_theo_quy" and isinstance(data[0], str)):
                    continue
                expected = dict(zip(headers, data))
                loaded = actual.pop(number, None)
                require(loaded is not None, f"Thiếu {sheet}!{number}")
                for src_col, dw_col in mapping.items():
                    require(comparable(expected[src_col]) == comparable(loaded[dw_col]),
                            f"Sai {sheet}!{number}, cột {src_col}")
                if sheet == "Thi_phan_ca_nam":
                    require(loaded["loai_ky"] == "Năm" and loaded["quy"] is None, f"Sai grain năm: {sheet}!{number}")
                if sheet == "Doanh_so_TMDT":
                    require((loaded["doi_tuong"] == "Toàn ngành") == (loaded["thuong_hieu"] is None),
                            f"Sai cấp tổng hợp: {sheet}!{number}")
                counts[sheet] += 1
            require(not actual, f"Thừa dòng kho cho {sheet}: {sorted(actual)}")
        references = set(conn.execute(text(f"SELECT ma_nguon, link_nguon FROM {DW}.dim_nguon")).tuples())
        expected_refs = {(r[0], r[6]) for r in list(book["Nguon_du_lieu"].values)[1:] if r[0] is not None}
        require(references == expected_refs, "Danh mục mã/URL nguồn khác Excel")
        staged_rows = sum(sum(any(v is not None for v in row) for row in sheet.values) for sheet in book)
        run_id = conn.execute(text(f"""
            SELECT run_id FROM {SOURCE}.etl_run WHERE trang_thai='success' AND workbook_sha256=:sha
            ORDER BY ket_thuc DESC LIMIT 1
        """), {"sha": sha256(contents).hexdigest()}).scalar()
        run_rows = conn.execute(text(f"""
            SELECT COUNT(*), COUNT(DISTINCT sheet) FROM {SOURCE}.staging_excel WHERE run_id=:run_id
        """), {"run_id": run_id}).one()
        require(tuple(run_rows) == (staged_rows, len(book.sheetnames)), "Staging thiếu dòng hoặc thiếu sheet")
    finally:
        book.close()
    return f"{sum(counts.values())} dòng nghiệp vụ, {len(expected_refs)} tham chiếu, {staged_rows} dòng staging"


def business_duplicates(conn):
    for name, fields in BUSINESS_KEYS.items():
        key = ", ".join(fields)
        dup = conn.execute(text(f"""
            SELECT {key} FROM {DW}.fact_{name}
            GROUP BY {key} HAVING COUNT(*) > 1 LIMIT 1
        """)).first()
        require(dup is None, f"Trùng khóa nghiệp vụ {name}")
    return f"{len(BUSINESS_KEYS)} grain có khóa duy nhất"


def foreign_keys(conn):
    constraints = conn.execute(text("""
        SELECT CONSTRAINT_SCHEMA, TABLE_NAME, CONSTRAINT_NAME, COLUMN_NAME,
               REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME
        FROM information_schema.KEY_COLUMN_USAGE
        WHERE CONSTRAINT_SCHEMA IN (:src, :dw) AND REFERENCED_TABLE_NAME IS NOT NULL
        ORDER BY CONSTRAINT_SCHEMA, TABLE_NAME, CONSTRAINT_NAME, ORDINAL_POSITION
    """), {"src": SOURCE, "dw": DW})
    groups = {}
    for db, table, name, col, ref, ref_col in constraints:
        groups.setdefault((db, table, name, ref), []).append((col, ref_col))
    require(sum(db == DW for db, *_ in groups) == 22, "Thiếu khóa ngoại Galaxy Schema")
    require(sum(db == SOURCE for db, *_ in groups) == 25, "Thiếu khóa ngoại Source/Staging")
    for (db, table, name, ref), cols in groups.items():
        join = " AND ".join(f"c.{col}=p.{ref_col}" for col, ref_col in cols)
        non_null = " AND ".join(f"c.{col} IS NOT NULL" for col, _ in cols)
        orphan = conn.execute(text(f"""
            SELECT 1 FROM {db}.{table} c LEFT JOIN {db}.{ref} p ON {join}
            WHERE {non_null} AND p.{cols[0][1]} IS NULL LIMIT 1
        """)).first()
        require(orphan is None, f"Khóa ngoại mồ côi {db}.{name}")
    return f"{len(groups)} khóa ngoại, không có khóa mồ côi"


def olap(conn):
    results = compare_olap(conn)
    for row in results:
        require(row["bang_nhau"] and row["dong_dw"] > 0, f"Truy vấn lệch: {row['truy_van']}")
    return ", ".join(f"{row['truy_van']}={row['dong_dw']}" for row in results)


def idempotency():
    with pipeline_connection() as locked:
        conn, _ = locked
        with conn.begin():
            before = (snapshot(conn, SOURCE, False), snapshot(conn, DW, True))
        run_real_etl(connection=locked)
        with conn.begin():
            after = (snapshot(conn, SOURCE, False), snapshot(conn, DW, True))
        require(before == after, "Chạy lặp thay đổi bản ghi Source/DW")
        return "Snapshot 11 bảng mỗi DB giữ nguyên sau lần import lặp"


def failed_snapshot():
    with pipeline_connection() as (conn, _):
        with conn.begin():
            before = (snapshot(conn, SOURCE, False), snapshot(conn, DW, True))
            staged = [dict(row) for row in conn.execute(text(f"""
                SELECT s.sheet, s.dong_excel, s.payload FROM {SOURCE}.staging_excel s
                WHERE s.run_id = (
                    SELECT run_id FROM {SOURCE}.etl_run WHERE trang_thai='success'
                    ORDER BY ket_thuc DESC LIMIT 1
                ) ORDER BY s.sheet, s.dong_excel
            """)).mappings()]
        valid = WorkbookTransform().transform(staged)
        target = next(row for row in staged if row["sheet"] == "Chi_tiet_san_pham" and row["dong_excel"] == 2)
        values = json.loads(target["payload"])
        values[7] = -1
        target["payload"] = json.dumps(values)
        invalid = WorkbookTransform().transform(staged)
        require(any(sheet == "Chi_tiet_san_pham" and number == 2 and "gia_ban_vnd" in reason
                    for sheet, number, reason in invalid.rejects), "Transform đã chấp nhận giá âm")
        require(not valid.rejects, f"Snapshot kiểm thử không hợp lệ: {valid.rejects[:1]}")
        valid.rows["gia_san_pham"].popitem()
        with conn.begin() as txn:
            publish(conn, valid)
            count = conn.execute(text(f"SELECT COUNT(*) FROM {DW}.fact_gia_san_pham")).scalar()
            require(count == len(before[1]["gia_san_pham"]) - 1, "Snapshot thử chưa được tải trong transaction")
            txn.rollback()
        with conn.begin():
            after = (snapshot(conn, SOURCE, False), snapshot(conn, DW, True))
        require(before == after, "Snapshot bị đổi sau rollback")
    return "Giá âm bị loại trong bộ nhớ, rollback giữ nguyên snapshot hai DB"


def incomplete_snapshot():
    with pipeline_connection() as locked:
        conn, _ = locked
        with conn.begin():
            before = (snapshot(conn, SOURCE, False), snapshot(conn, DW, True))
        for sheet, empty, message in (
            (LISTINGS, True, "không có dòng dữ liệu"),
            (YEARS, False, "Sụt số dòng bất thường"),
        ):
            workbook = load_workbook(WORKBOOK)
            try:
                rows = workbook[sheet].max_row
                if empty:
                    workbook[sheet].delete_rows(2, rows - 1)
                else:
                    workbook[sheet].delete_rows(rows)
                buffer = BytesIO()
                workbook.save(buffer)
                contents = buffer.getvalue()
            finally:
                workbook.close()
            # Run the normal loader in savepoints. Roll back the test audit and staging afterwards.
            with conn.begin() as transaction:
                with patch("etl.real_pipeline.run_sql_file"), patch.object(conn, "begin", side_effect=conn.begin_nested):
                    try:
                        load_workbook_snapshot(WORKBOOK.name, contents, connection=locked)
                    except ValueError as exc:
                        require(message in str(exc) and sheet in str(exc), f"Lỗi không đúng kỳ vọng: {exc}")
                    else:
                        raise AssertionError(f"Snapshot thiếu dữ liệu {sheet} đã được chấp nhận")
                audit = conn.execute(text(f"""
                    SELECT r.trang_thai, e.sheet, e.dong_excel, e.ly_do
                    FROM {SOURCE}.etl_run r JOIN {SOURCE}.etl_reject e USING (run_id)
                    WHERE r.workbook_sha256=:sha
                """), {"sha": sha256(contents).hexdigest()}).one()
                require(audit[:3] == ("failed", sheet, 0) and message in audit[3], f"Sai audit: {audit}")
                after = (snapshot(conn, SOURCE, False), snapshot(conn, DW, True))
                require(before == after, f"Snapshot đã thay đổi khi từ chối {sheet}")
                transaction.rollback()
    return "Sheet rỗng và thiếu 1/5 dòng thị phần năm bị từ chối, Source/DW giữ nguyên"


def run_tests(*, rerun=False):
    results = []

    def check(name, function, *args):
        try:
            results.append({"kiem_tra": name, "trang_thai": "PASS", "chi_tiet": function(*args)})
        except Exception as exc:
            results.append({"kiem_tra": name, "trang_thai": "FAIL", "chi_tiet": str(exc)})

    engine = get_engine()
    try:
        with engine.connect() as conn:
            for name, function in (
                ("Excel, NULL, provenance và staging", workbook_reconciliation),
                ("Từng bản ghi Source ↔ DW", same_rows),
                ("Trùng khóa nghiệp vụ", business_duplicates),
                ("Khóa ngoại", foreign_keys),
                ("OLAP Source ↔ DW", olap),
            ):
                check(name, function, conn)
    finally:
        engine.dispose()
    if rerun:
        check("Từ chối giá âm và rollback", failed_snapshot)
        check("Chặn snapshot rỗng và sụt dòng", incomplete_snapshot)
        check("Import idempotent", idempotency)
        csv_report("data_quality.csv", results)
    return results

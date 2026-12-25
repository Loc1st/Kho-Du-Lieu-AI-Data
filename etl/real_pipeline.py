"""Publish a validated workbook snapshot to both real databases atomically."""
from __future__ import annotations

from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from sqlalchemy import text

from common.db import DATA_DIR, REAL_DW_DB, REAL_SOURCE_DB, SQL_DIR, get_engine, run_sql_file
from etl.real_workbook import DIMENSIONS, FACTS, TABLES, WorkbookTransform, extract

WORKBOOK = DATA_DIR / "real" / "raw" / "du-lieu-ban-dien-thoai-viet-nam.xlsx"
MAX_SHEET_LOSS_PERCENT = 10


@contextmanager
def pipeline_connection():
    engine = get_engine()
    try:
        with engine.connect() as conn:
            if conn.execute(text("SELECT GET_LOCK('phone_real_pipeline', 30)")).scalar() != 1:
                raise TimeoutError("Không lấy được khóa ETL dữ liệu thực")
            conn.commit()
            try:
                yield conn, engine
            finally:
                conn.rollback()
                conn.execute(text("SELECT RELEASE_LOCK('phone_real_pipeline')"))
                conn.commit()
    finally:
        engine.dispose()


def insert_rows(conn, table, rows):
    rows = list(rows)
    if rows:
        columns = ", ".join(rows[0])
        values = ", ".join(f":{key}" for key in rows[0])
        conn.execute(text(f"INSERT INTO {table} ({columns}) VALUES ({values})"), rows)


def check_snapshot_completeness(conn, snapshot):
    if snapshot.rejects:
        return
    counts = " UNION ALL ".join(
        f"SELECT sheet, COUNT(*) FROM {REAL_SOURCE_DB}.{table} GROUP BY sheet"
        for table in FACTS
    )
    published = dict(conn.execute(text(counts)).tuples().all())
    for stat in snapshot.stats:
        sheet = stat["sheet"]
        if sheet not in TABLES:
            continue
        current = stat["so_dong_hop_le"]
        previous = published.get(sheet, 0)
        if (previous - current) * 100 > MAX_SHEET_LOSS_PERCENT * previous:
            snapshot.rejects.append((
                sheet, 0,
                f"Sụt số dòng bất thường: {previous} → {current} (ngưỡng {MAX_SHEET_LOSS_PERCENT}%)",
            ))


def publish(conn, snapshot):
    pairs = [(name, f"dim_{name}") for name in DIMENSIONS]
    pairs.extend((name, f"fact_{name}") for name in FACTS)
    for source, target in reversed(pairs):
        conn.execute(text(f"DELETE FROM {REAL_DW_DB}.{target}"))
        conn.execute(text(f"DELETE FROM {REAL_SOURCE_DB}.{source}"))
    for source, target in pairs:
        src, dst = f"{REAL_SOURCE_DB}.{source}", f"{REAL_DW_DB}.{target}"
        rows = list(snapshot.rows[source].values())
        if rows:
            insert_rows(conn, src, rows)
            columns = ", ".join(rows[0])
            conn.execute(text(f"INSERT INTO {dst} ({columns}) SELECT {columns} FROM {src}"))


def finish(conn, run_id, status, error=None):
    conn.execute(text(f"""
        UPDATE {REAL_SOURCE_DB}.etl_run
        SET trang_thai=:status, ket_thuc=CURRENT_TIMESTAMP(6), loi=:error
        WHERE run_id=:run_id
    """), {"run_id": run_id, "status": status, "error": error})


def run_real_etl(workbook=WORKBOOK, *, connection=None):
    workbook = Path(workbook)
    return load_workbook_snapshot(workbook.name, workbook.read_bytes(), connection=connection)


def load_workbook_snapshot(filename, data, *, connection=None):
    if connection is None:
        with pipeline_connection() as locked:
            return load_workbook_snapshot(filename, data, connection=locked)
    conn, engine = connection
    run_id = uuid4().hex
    run_sql_file(engine, SQL_DIR / "06_real_schema.sql")
    run_sql_file(engine, SQL_DIR / "07_real_olap_views.sql")
    with conn.begin():
        # A run left open after process termination can only belong to a previous lock holder.
        conn.execute(text(f"""
            UPDATE {REAL_SOURCE_DB}.etl_run
            SET trang_thai='failed', ket_thuc=CURRENT_TIMESTAMP(6), loi='Tiến trình ETL bị gián đoạn'
            WHERE trang_thai='running'
        """))
        insert_rows(conn, f"{REAL_SOURCE_DB}.etl_run", [{
            "run_id": run_id, "workbook": filename,
            "workbook_sha256": sha256(data).hexdigest(), "trang_thai": "running",
        }])
    try:
        with conn.begin():
            insert_rows(conn, f"{REAL_SOURCE_DB}.staging_excel", (
                dict(row, run_id=run_id) for row in extract(data)
            ))
        with conn.begin():
            staged = conn.execute(text(f"""
                SELECT sheet, dong_excel, payload FROM {REAL_SOURCE_DB}.staging_excel
                WHERE run_id=:run_id ORDER BY sheet, dong_excel
            """), {"run_id": run_id}).mappings()
            snapshot = WorkbookTransform().transform(staged)
            check_snapshot_completeness(conn, snapshot)
            insert_rows(conn, f"{REAL_SOURCE_DB}.etl_sheet", (
                dict(stat, run_id=run_id) for stat in snapshot.stats
            ))
            insert_rows(conn, f"{REAL_SOURCE_DB}.etl_reject", (
                {"run_id": run_id, "sheet": sheet, "dong_excel": row, "ly_do": reason}
                for sheet, row, reason in snapshot.rejects
            ))
        if snapshot.rejects:
            sheet, row, reason = snapshot.rejects[0]
            raise ValueError(f"{len(snapshot.rejects)} lỗi dữ liệu. {sheet}!{row}: {reason}")
        with conn.begin():
            publish(conn, snapshot)
            finish(conn, run_id, "success")
    except Exception as exc:
        with conn.begin():
            finish(conn, run_id, "failed", str(exc) if isinstance(exc, ValueError) else type(exc).__name__)
        raise
    return {"run_id": run_id, "staging": sum(s["so_dong_staging"] for s in snapshot.stats),
            "tables": {table: len(rows) for table, rows in snapshot.rows.items()}}

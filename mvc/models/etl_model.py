"""Audit a real import run and display measured quality and benchmark results."""
import csv
import json

from analysis.benchmark import REAL_OUTPUT
from mvc.models.base import query_records, src_engine
from tests.run_dq_tests import run_tests


def read_report(name):
    path = REAL_OUTPUT / name
    if path.exists():
        with path.open(encoding="utf-8-sig", newline="") as file:
            return list(csv.DictReader(file))
    return []


def get_etl_and_quality_data(run_id=None):
    logs = query_records(src_engine, """
        SELECT run_id, workbook, workbook_sha256, trang_thai, bat_dau, ket_thuc, loi
        FROM etl_run ORDER BY bat_dau DESC LIMIT 20
    """)
    current = run_id or (logs[0]["run_id"] if logs else None)
    if run_id and not any(row["run_id"] == run_id for row in logs):
        raise ValueError("Lần chạy không thuộc 20 lần nhập gần nhất")
    params = {"run_id": current}
    quality = query_records(src_engine, """
        SELECT sheet, so_dong_staging, so_dong_du_lieu, so_dong_hop_le, so_dong_loi, null_theo_cot
        FROM etl_sheet WHERE run_id=:run_id ORDER BY sheet
    """, params)
    for row in quality:
        row["null_theo_cot"] = json.loads(row["null_theo_cot"])
    rejects = query_records(src_engine, """
        SELECT sheet, dong_excel, ly_do
        FROM etl_reject WHERE run_id=:run_id ORDER BY sheet, dong_excel LIMIT 100
    """, params)
    return {"run_id": current, "logs": logs, "quality": quality, "rejects": rejects,
            "tests": read_report("data_quality.csv"), "benchmark": read_report("benchmark.csv")}


def execute_test_suite():
    return run_tests()

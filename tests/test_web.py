"""Offline regressions for filtering and the SELECT Playground."""
import unittest

from common.db import REAL_DW_DB, REAL_SOURCE_DB
from mvc.models.olap_model import build_filters
from mvc.models.sql_model import validate_select


class WebSafetyTests(unittest.TestCase):
    def test_select_allows_real_aggregates(self):
        validate_select("SELECT AVG(gia_ban_vnd) FROM fact_gia_san_pham", REAL_DW_DB)
        validate_select("SELECT COUNT(*) FROM danh_gia", REAL_SOURCE_DB)

    def test_select_rejects_unsupported_inputs(self):
        queries = (
            "DELETE FROM fact_gia_san_pham", "SELECT * FROM phone_dw.fact_ban_hang",
            "SELECT SLEEP(10)", "SELECT 1; SELECT 2", "SELECT /* comment */ 1",
            "SELECT COUNT(*) FROM fact_gia_san_pham, dim_nguon",
        )
        for sql in queries:
            with self.subTest(sql=sql), self.assertRaises(ValueError):
                validate_select(sql, REAL_DW_DB)

    def test_filters_match_dataset(self):
        for filters in (
            {"dataset": "unknown"}, {"quy": "0"}, {"dataset": "ban_le", "nam": "bad"},
            {"dataset": "danh_gia", "phan_khuc_gia": "3–<6 triệu"},
        ):
            with self.subTest(filters=filters), self.assertRaises(ValueError):
                build_filters(filters)
        dataset, where, params = build_filters({"dataset": "thi_phan", "nam": "2025", "thuong_hieu": "Apple"})
        self.assertEqual(dataset, "thi_phan")
        self.assertIn("nam = :nam", where)
        self.assertNotIn("Apple", where)
        self.assertEqual(params, {"nam": 2025, "thuong_hieu": "Apple"})

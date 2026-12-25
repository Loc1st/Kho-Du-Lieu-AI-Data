"""Regression cases mutate existing workbook rows in memory only."""
import json
import unittest

from etl.real_pipeline import WORKBOOK
from etl.real_workbook import HEADERS, LISTINGS, QUARTERS, TABLES, WorkbookTransform, extract


class WorkbookValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.staged = list(extract(WORKBOOK.read_bytes()))

    def transform(self, changes, empty_sheet=None):
        staged = []
        for row in self.staged:
            sheet, number = row["sheet"], row["dong_excel"]
            if sheet == empty_sheet and number != 1:
                continue
            if (sheet, number) in changes:
                values = json.loads(row["payload"])
                fields = HEADERS[sheet].split()
                for name, value in changes[sheet, number].items():
                    values[fields.index(name)] = value
                row = dict(row, payload=json.dumps(values))
            staged.append(row)
        return WorkbookTransform().transform(staged)

    def test_every_business_sheet_requires_rows(self):
        for sheet in TABLES:
            with self.subTest(sheet=sheet):
                snapshot = self.transform({}, empty_sheet=sheet)
                self.assertTrue(any(s == sheet and number == 0 and "không có dòng" in why
                                    for s, number, why in snapshot.rejects))
                stats = next(stat for stat in snapshot.stats if stat["sheet"] == sheet)
                self.assertEqual(stats["so_dong_du_lieu"], 0)

    def test_prices_keep_null_and_accept_rounding(self):
        prices = {"gia_goc_vnd": 10000, "gia_ban_vnd": 9049}
        cases = (
            ({**prices, "giam_gia_phan_tram": 0.1}, None),
            ({**prices, "giam_gia_phan_tram": 0.11}, "giam_gia_phan_tram"),
            ({"gia_goc_vnd": 10000, "gia_ban_vnd": 10001, "giam_gia_phan_tram": None}, "gia_goc_vnd"),
            ({**prices, "giam_gia_phan_tram": None}, None),
            ({**prices, "gia_goc_vnd": None, "giam_gia_phan_tram": 0.1}, None),
        )
        for change, error in cases:
            with self.subTest(change=change):
                snapshot = self.transform({(LISTINGS, 2): change})
                if error:
                    self.assertTrue(any(s == LISTINGS and n == 2 and error in reason
                                        for s, n, reason in snapshot.rejects))
                else:
                    self.assertEqual(snapshot.rejects, [])
                    row = next(r for r in snapshot.rows["gia_san_pham"].values() if r["dong_excel"] == 2)
                    for field, value in change.items():
                        if value is None:
                            self.assertIsNone(row[field])

    def test_market_totals_allow_rounding_but_reject_larger_excess(self):
        for shares, expect_rejection in (((0.55, 0.46, 0, 0, 0), False), ((0.55, 0.48, 0, 0, 0), True)):
            with self.subTest(shares=shares):
                snapshot = self.transform({
                    (QUARTERS, number): {"thi_phan": value} for number, value in enumerate(shares, start=2)
                })
                failures = [r for r in snapshot.rejects if "Tổng thị phần" in r[2]]
                self.assertEqual(len(failures), 5 if expect_rejection else 0)
                if expect_rejection:
                    self.assertEqual({failure[1] for failure in failures}, set(range(2, 7)))

    def test_market_totals_keep_sources_and_scopes_separate(self):
        for separate_group in ({"to_chuc_nguon": "Omdia"}, {"pham_vi": None}):
            with self.subTest(separate_group=separate_group):
                snapshot = self.transform({
                    (QUARTERS, 2): {"thi_phan": 0.6, **separate_group},
                    (QUARTERS, 3): {"thi_phan": 0.6},
                    (QUARTERS, 4): {"thi_phan": 0},
                    (QUARTERS, 5): {"thi_phan": 0},
                    (QUARTERS, 6): {"thi_phan": 0},
                })
                self.assertEqual(snapshot.rejects, [])

    def test_missing_share_is_rejected_as_a_missing_measure(self):
        snapshot = self.transform({(QUARTERS, 2): {"thi_phan": None}})
        self.assertTrue(any(s == QUARTERS and n == 2 and "thi_phan" in reason
                            for s, n, reason in snapshot.rejects))

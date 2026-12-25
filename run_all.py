"""Import and verify the public Vietnamese phone market workbook."""
import argparse
import json

from analysis.benchmark import run_benchmark
from etl.real_pipeline import run_real_etl
from tests.api_smoke import run_smoke
from tests.run_dq_tests import run_tests


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", default="real-all",
                        choices=("real-all", "real-etl", "tests", "olap", "benchmark"))
    mode = parser.parse_args(argv).mode
    ok = True
    if mode in ("real-all", "real-etl"):
        print(json.dumps(run_real_etl(), ensure_ascii=False))
    if mode in ("real-all", "tests"):
        for row in run_tests(rerun=True):
            print(row["trang_thai"], row["kiem_tra"], "–", row["chi_tiet"])
            ok = ok and row["trang_thai"] == "PASS"
    if mode in ("real-all", "olap", "benchmark"):
        for row in run_benchmark(repeats=1 if mode == "olap" else 5):
            print(json.dumps(row, ensure_ascii=False))
            ok = ok and row["bang_nhau"]
    if mode == "real-all":
        api_ok = run_smoke()
        ok = ok and api_ok
    return int(not ok)


if __name__ == "__main__":
    raise SystemExit(main())

"""Test the additional exercises with generated CSV fixtures, not tracked data."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ExerciseTests(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.folder = Path(self.workspace.name)
        self.env = dict(os.environ, MPLBACKEND="Agg",
                        MPLCONFIGDIR=str(self.folder / "mpl-cache"))

    def csv(self, name, data):
        path = self.folder / name
        path.write_text(data, encoding="utf-8")
        return path

    def run_script(self, relative, *args):
        return subprocess.run([sys.executable, str(ROOT / relative),
                               *map(str, args)], cwd=self.folder, env=self.env,
                              capture_output=True, text=True, timeout=45)

    def test_filter_exact_and_quotes(self):
        data = self.csv("filter.csv", 'name,kind\n"Fake, A",active\nFake B,inactive\nFake C,active\n')
        result = self.run_script("Data Filtering tool/day9.py", data,
                                 "--column", "kind", "--equals", "active")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, 'name,kind\n"Fake, A",active\nFake C,active\n')
        self.assertEqual(data.read_text(), 'name,kind\n"Fake, A",active\nFake B,inactive\nFake C,active\n')

    def test_filter_no_matches_and_invalid_column(self):
        data = self.csv("filter.csv", "name,kind\nFake A,active\n")
        result = self.run_script("Data Filtering tool/day9.py", data,
                                 "--column", "kind", "--equals", "unknown")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "name,kind\n")
        result = self.run_script("Data Filtering tool/day9.py", data,
                                 "--column", "missing", "--equals", "active")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not found", result.stderr)

    def test_filter_malformed(self):
        data = self.csv("filter.csv", "name,kind\nFake A\n")
        result = self.run_script("Data Filtering tool/day9.py", data,
                                 "--column", "kind", "--equals", "active")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Malformed row", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_capstone_computed_summary_and_daily_order(self):
        # The input dates are unsorted and the first date has two transactions.
        data = self.csv("sales.csv", "DATE,PRODUCT,REGION,SALES\n"
                        "2026-12-03,Tablet,East,2\n"
                        "2026-12-01,Phone,South,5\n"
                        "2026-12-01,Phone,South,4\n"
                        "2026-12-02,Tablet,East,1\n")
        result = self.run_script("Open dataset Capstone Project/day20.py", data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Total Sales: 12", result.stdout)
        self.assertIn("Top Product: Phone", result.stdout)
        self.assertIn("Best Region: South", result.stdout)
        self.assertIn("Lowest-sales Product: Tablet", result.stdout)
        self.assertIn("decreased from 9 (2026-12-01) to 2 (2026-12-03)", result.stdout)
        self.assertNotIn("Laptop generated", result.stdout)

    def test_capstone_one_day_and_invalid_input(self):
        data = self.csv("sales.csv", "DATE,PRODUCT,REGION,SALES\n"
                        "2026-12-01,A,X,0\n")
        result = self.run_script("Open dataset Capstone Project/day20.py", data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Only one recorded sales date", result.stdout)
        empty = self.csv("empty.csv", "DATE,PRODUCT,REGION,SALES\n")
        result = self.run_script("Open dataset Capstone Project/day20.py", empty)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No complete sales rows", result.stderr)

    def test_capstone_handles_returns_without_pie_failure(self):
        data = self.csv("sales.csv", "DATE,PRODUCT,REGION,SALES\n"
                        "2026-12-01,A,X,-10\n2026-12-02,B,Y,20\n")
        result = self.run_script("Open dataset Capstone Project/day20.py", data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Total Sales: 10", result.stdout)
        self.assertIn("Top Product: B", result.stdout)

    def test_stock_range_not_volatility(self):
        data = self.csv("stock.csv", "date,price\n2026-01-01,10.5\n"
                        "2026-01-02,17.5\n2026-01-03,12.5\n")
        result = self.run_script("Stock-Time series analysis/Day19.py", data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Price Range (highest - lowest): 7.0", result.stdout)
        self.assertNotIn("Volatility:", result.stdout)

    def test_stock_missing_and_empty(self):
        data = self.csv("empty.csv", "date,price\n")
        result = self.run_script("Stock-Time series analysis/Day19.py", data)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No stock price rows", result.stderr)
        result = self.run_script("Stock-Time series analysis/Day19.py", self.folder / "missing.csv")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cannot read prices", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)

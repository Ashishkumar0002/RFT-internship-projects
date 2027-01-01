"""Regression tests: all data created here is synthetic, never tracked datasets."""
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MOVIE = ROOT / "movie Dataset Analysis" / "day18.py"
DIST = ROOT / "Distribution Analysis" / "day13.py"
LOGS = [ROOT / "simple log analyzer" / "day4.py",
        ROOT / "Simple log analyzer" / "day10.py"]


class AnalysisRegressionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.other_cwd = self.root / "different cwd"
        self.other_cwd.mkdir()
        self.env = os.environ.copy()
        self.env["MPLBACKEND"] = "Agg"
        self.env["MPLCONFIGDIR"] = str(self.root / "mpl-cache")

    def copy_script(self, source, folder):
        path = self.root / folder / source.name
        path.parent.mkdir()
        shutil.copyfile(source, path)
        return path

    def run_script(self, path, *args):
        return subprocess.run([sys.executable, str(path), *map(str, args)],
                              cwd=self.other_cwd, env=self.env, capture_output=True,
                              text=True, timeout=30)

    def test_movie_default_filename_from_unrelated_cwd(self):
        script = self.copy_script(MOVIE, "movie")
        (script.parent / "movies.scv").write_text(
            "movie,rating,genre,revenue\nSynthetic-A,9,Drama,100\n"
            "Synthetic-B,7,Action,40\nSynthetic-C,8,Drama,30\n", encoding="utf-8")
        result = self.run_script(script)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Highest Rated Movie: Synthetic-A", result.stdout)
        self.assertIn("Most Profitable Genre: Drama", result.stdout)
        self.assertIn("Average Rating: 8.0", result.stdout)

    def test_movie_custom_path_and_missing_file(self):
        script = self.copy_script(MOVIE, "movie")
        custom = self.root / "custom.csv"
        custom.write_text("movie,rating,genre,revenue\nSynthetic-A,9,Drama,100\n"
                          "Synthetic-B,8,Action,20\n", encoding="utf-8")
        self.assertEqual(self.run_script(script, custom).returncode, 0)
        missing = self.run_script(script)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("Movie CSV not found", missing.stderr)
        self.assertNotIn("Traceback", missing.stderr)

    def test_distribution_default_synthetic_and_even_median(self):
        script = self.copy_script(DIST, "distribution")
        # Copy only the explicitly labeled synthetic fixture added by this patch.
        shutil.copyfile(DIST.parent / "students.synthetic.csv",
                        script.parent / "students.synthetic.csv")
        result = self.run_script(script)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Mean: 37.5", result.stdout)
        self.assertIn("Median: 30.0", result.stdout)
        self.assertIn("heuristic: right-skew indication", result.stdout)

    def test_distribution_explicit_odd_file(self):
        script = self.copy_script(DIST, "distribution")
        csv_path = self.root / "odd.csv"
        csv_path.write_text("name,m,s,e\nFake-1,3,3,3\n"
                            "Fake-2,6,6,6\nFake-3,9,9,9\n", encoding="utf-8")
        result = self.run_script(script, csv_path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Median: 6.0", result.stdout)
        self.assertIn("not proof of symmetry", result.stdout)

    def test_distribution_missing_and_empty_files(self):
        script = self.copy_script(DIST, "distribution")
        missing = self.run_script(script, self.root / "missing.csv")
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("Student CSV not found", missing.stderr)
        empty = self.root / "empty.csv"
        empty.write_text("name,m,s,e\n", encoding="utf-8")
        result = self.run_script(script, empty)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("contains no student rows", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_distribution_malformed_input(self):
        script = self.copy_script(DIST, "distribution")
        malformed = self.root / "bad.csv"
        malformed.write_text("name,m,s,e\nFake,not-a-number,2,3\n", encoding="utf-8")
        result = self.run_script(script, malformed)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cannot read marks", result.stderr)

    def test_both_log_entrypoints(self):
        for path in LOGS:
            with self.subTest(path=path.name):
                result = self.run_script(path)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("Most Frequent: ERROR", result.stdout)
                self.assertIn("'ERROR': 2", result.stdout)

    def test_both_log_parsers_exact_severity_blank_no_matches_ties(self):
        for i, path in enumerate(LOGS):
            with self.subTest(path=path.name):
                spec = importlib.util.spec_from_file_location(f"log_fixture_{i}", path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                counts, most = module.analyze_logs(
                    [" error file mentions INFO WARNING", "info error detail",
                     "  ", None, "DEBUG ERROR", "ERRORISH text"])
                self.assertEqual(counts, {"ERROR": 1, "INFO": 1, "WARNING": 0})
                self.assertEqual(most, ["ERROR", "INFO"])
                counts, most = module.analyze_logs(["", "  ", "unknown", None])
                self.assertEqual(counts, {"ERROR": 0, "INFO": 0, "WARNING": 0})
                self.assertIsNone(most)
                counts, most = module.analyze_logs(["WARNING", "warning extra"])
                self.assertEqual(counts["WARNING"], 2)
                self.assertEqual(most, "WARNING")


if __name__ == "__main__":
    unittest.main(verbosity=2)

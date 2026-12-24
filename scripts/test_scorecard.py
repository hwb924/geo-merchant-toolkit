import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from itertools import product
from pathlib import Path
from unittest.mock import patch

import scorecard


SAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sample-scores.csv"
DATE = "2026-01-05"
QUESTIONS = ["Q1", "Q2", "Q3", "Q4", "Q5"]
PLATFORMS = ["Doubao", "DeepSeek", "Qianwen", "BaiduAI", "Yuanbao"]
CELL = ["--date", DATE, "--question", "Q3", "--platform", "Doubao"]


def run_cli(command, path, *args):
    output = io.StringIO()
    with patch("sys.argv", ["scorecard.py", command, str(path), *args]):
        with redirect_stdout(output):
            scorecard.main()
    return output.getvalue()


class ScorecardTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "scores.csv"

    def init_round(self):
        args = ["--date", DATE]
        for question in QUESTIONS:
            args.extend(["--question", question])
        run_cli("init", self.path, *args)

    def test_init_creates_blank_grid(self):
        self.init_round()
        expected = [
            dict(date=DATE, question=q, platform=p, score="", source_url="", note="")
            for q, p in product(QUESTIONS, PLATFORMS)
        ]
        self.assertCountEqual(scorecard.read_rows(self.path), expected)

    def test_add_fills_then_updates_only_one_cell(self):
        self.init_round()
        expected = scorecard.read_rows(self.path)
        cell = next(row for row in expected
                    if row["question"] == "Q3" and row["platform"] == "Doubao")
        source = "https://example.com/article"
        run_cli("add", self.path, *CELL, "--score", "2", "--source", source)
        cell.update(score="2", source_url=source)
        self.assertEqual(scorecard.read_rows(self.path), expected)

        run_cli("add", self.path, *CELL, "--score", "3", "--note", "recommended")
        cell.update(score="3", note="recommended")
        self.assertEqual(scorecard.read_rows(self.path), expected)

    def test_report_sample_rounds_and_averages(self):
        report = run_cli("report", SAMPLE)
        self.assertIn("Rounds: 5 | scored cells: 125", report)
        self.assertRegex(report, r"2026-01-19: 0/75 +avg 0\.00 .*\(\+0 vs prev\)")
        self.assertRegex(report, r"2026-03-02: 21/75 +avg 0\.84 .*\(\+11 vs prev\)")
        self.assertRegex(report, r"Doubao +avg 0\.60 +over 25 cells")
        self.assertIn("avg 0.44  over 25 cells  Which driving school in Springfield is good?", report)

    def test_report_counts_zero_but_skips_blanks(self):
        self.init_round()
        run_cli("add", self.path, *CELL, "--score", "0")
        report = run_cli("report", self.path)
        self.assertIn("scored cells: 1 | blank cells: 24", report)
        self.assertIn("0/3  avg 0.00", report)

    def test_add_rejects_invalid_scores_without_writing(self):
        self.init_round()
        before = self.path.read_bytes()
        for value in ("-1", "4", "bad"):
            with self.subTest(score=value), redirect_stderr(io.StringIO()) as errors:
                with self.assertRaises(SystemExit) as exit_info:
                    run_cli("add", self.path, *CELL, "--score", value)
                self.assertEqual(exit_info.exception.code, 2)
                self.assertIn("--score", errors.getvalue())
                self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_scores_in_csv(self):
        with self.assertRaisesRegex(SystemExit, "invalid score"):
            scorecard.scored([{"score": "bad"}])
        with self.assertRaisesRegex(SystemExit, "out of range"):
            scorecard.scored([{"score": "4"}])

    def test_missing_file(self):
        with self.assertRaisesRegex(SystemExit, "empty or missing"):
            run_cli("report", self.path)
        with self.assertRaisesRegex(SystemExit, "no matching blank cell"):
            run_cli("add", self.path, *CELL, "--score", "1")
        self.assertFalse(self.path.exists())

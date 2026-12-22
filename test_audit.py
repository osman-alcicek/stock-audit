import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from audit import compare


class StockTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.left = Path(folder.name) / "ledger.csv"
        self.right = Path(folder.name) / "count.csv"

    def run_pair(self, left, right):
        for path, data in [(self.left, left), (self.right, right)]:
            path.write_text("sku,quantity\n" + data, encoding="utf-8-sig")
        return compare(self.left, self.right)

    def test_missing_is_not_zero(self):
        self.assertEqual(self.run_pair("A,0", "B,0"), [
            ("A", 0, None, None, "not_counted"),
            ("B", None, 0, None, "unlisted"),
        ])

    def test_signed_deltas_and_order(self):
        self.assertEqual(self.run_pair("B,1\nA,9", "A,5\nB,3"), [
            ("A", 9, 5, -4, "shortage"), ("B", 1, 3, 2, "surplus")
        ])

    def test_equal_quoted_sku(self):
        self.assertEqual(self.run_pair('"A,B",2', '"A,B",2'), [])

    def test_invalid_records(self):
        for row in ["A,-1", "A,1.2", ",1", "A,1\n A,2", "A", "A,1,2"]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.run_pair(row, "")

    def test_check_exit_codes(self):
        self.run_pair("A,1", "A,0")
        for path, code in [(self.left, 0), (self.right, 1)]:
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("audit.py")),
                 str(self.left), str(path), "--check"], capture_output=True
            )
            self.assertEqual(result.returncode, code)

from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).with_name("read_850.py")


class PurchaseOrderTests(unittest.TestCase):
    def test_valid_sample(self):
        result = subprocess.run(
            [sys.executable, SCRIPT],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS: Both control numbers are 0001.", result.stdout)
        self.assertIn("PASS: The order declares and contains 5 segments.", result.stdout)
        self.assertIn("PASS: The purchase order number is PO-1001.", result.stdout)
        self.assertNotIn("FAIL:", result.stdout)

    def test_unsupported_transaction(self):
        result = subprocess.run(
            [sys.executable, SCRIPT, "unsupported_transaction.edi"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("FAIL: Expected an 850 purchase order. Found 810.", result.stdout)
        self.assertNotIn("PASS:", result.stdout)

    def test_control_number_mismatch(self):
        result = subprocess.run(
            [sys.executable, SCRIPT, "850_control_mismatch.edi"],
            capture_output=True,
            text=True,
        )
        self.assertIn("FAIL: The order opens with 0001 and closes with 0002.", result.stdout)
        self.assertIn("PASS: The order declares and contains 5 segments.", result.stdout)
        self.assertIn("PASS: The purchase order number is PO-1001.", result.stdout)

    def test_segment_count_mismatch(self):
        result = subprocess.run(
            [sys.executable, SCRIPT, "850_segment_count_mismatch.edi"],
            capture_output=True,
            text=True,
        )
        self.assertIn("FAIL: The order declares 6 segments but contains 5.", result.stdout)
        self.assertIn("PASS: Both control numbers are 0001.", result.stdout)
        self.assertIn("PASS: The purchase order number is PO-1001.", result.stdout)

    def test_missing_po_number(self):
        result = subprocess.run(
            [sys.executable, SCRIPT, "850_missing_po_number.edi"],
            capture_output=True,
            text=True,
        )
        self.assertIn("PASS: Both control numbers are 0001.", result.stdout)
        self.assertIn("PASS: The order declares and contains 5 segments.", result.stdout)
        self.assertIn("FAIL: The purchase order number is missing from BEG03.", result.stdout)

    def test_corrected_order(self):
        result = subprocess.run(
            [sys.executable, SCRIPT, "850_corrected.edi"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS: Both control numbers are 0001.", result.stdout)
        self.assertIn("PASS: The order declares and contains 5 segments.", result.stdout)
        self.assertIn("PASS: The purchase order number is PO-1001.", result.stdout)
        self.assertNotIn("FAIL:", result.stdout)

    def test_truncated_order_line(self):
        result = subprocess.run(
            [sys.executable, SCRIPT, "850_truncated_po1.edi"],
            capture_output=True,
            text=True,
        )
        self.assertIn(
            "FAIL: A PO1 line ends before the expected item ID. Check the order line.",
            result.stdout,
        )
        self.assertIn("Line 2: ITEM-02 | 3 EA at 15.00 each", result.stdout)

    def test_empty_file(self):
        result = subprocess.run(
            [sys.executable, SCRIPT, "850_empty.edi"],
            capture_output=True,
            text=True,
        )
        self.assertIn("FAIL: A control number is missing.", result.stdout)
        self.assertIn(
            "FAIL: The SE segment count is missing or is not a number.",
            result.stdout,
        )
        self.assertIn("FAIL: The purchase order number is missing from BEG03.", result.stdout)
        self.assertNotIn("PASS:", result.stdout)
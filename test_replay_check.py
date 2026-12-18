import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).with_name("replay_check.py")

class Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.src, self.dst = [Path(temp.name) / name for name in ("originals", "backup")]
        for d in (self.src, self.dst):
            d.mkdir()

    def run_check(self, target=None):
        return subprocess.run([sys.executable, str(CLI), str(self.src),
                               str(self.dst if target is None else target), "--json"],
                              capture_output=True, text=True, check=False)

    def test_match_nested_case_extension_and_extra(self):
        for d in (self.src, self.dst):
            (d / "Game").mkdir()
            (d / "Game" / "Part 1.MP4").write_bytes(b"same")
        (self.dst / "unrelated.webm").write_bytes(b"extra")
        r = self.run_check()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["counts"], {"extra": 1, "verified": 1})

    def test_incomplete_changed_missing_and_empty(self):
        for n, data in {"changed.mp4": b"abc", "short.mp4": b"abcd",
                        "missing.mp4": b"a", "empty.mov": b""}.items():
            (self.src / n).write_bytes(data)
        for n, data in {"changed.mp4": b"xyz", "short.mp4": b"ab", "empty.mov": b""}.items():
            (self.dst / n).write_bytes(data)
        r = self.run_check()
        self.assertEqual(r.returncode, 1)
        self.assertEqual(json.loads(r.stdout)["counts"],
                         {"checksum_mismatch": 1, "empty": 1, "missing": 1, "size_mismatch": 1})

    def test_invalid_roots(self):
        self.assertEqual(self.run_check(self.src).returncode, 2)
        nested = self.src / "nested"
        nested.mkdir()
        self.assertEqual(self.run_check(nested).returncode, 2)

    def test_empty_source_is_not_success(self):
        self.assertEqual(self.run_check().returncode, 2)

if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Minimal positive and negative tests for the package consistency checker."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PACKAGE_ROOT = Path(__file__).resolve().parents[1]
CHECKER = PACKAGE_ROOT / "scripts/check_consistency.py"


class PromptTranslatorConsistencyTests(unittest.TestCase):
    def run_checker(self, mutate=None):
        with tempfile.TemporaryDirectory() as tmp:
            package_root = Path(tmp) / "prompt-translator"
            shutil.copytree(PACKAGE_ROOT, package_root)
            if mutate:
                mutate(package_root)
            return subprocess.run(
                [sys.executable, str(CHECKER), str(package_root)],
                capture_output=True,
                text=True,
                check=False,
            )

    def test_complete_content_passes(self):
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS: prompt-translator glossary is consistent", result.stdout)

    def test_readme_count_regression_fails_for_consistency(self):
        def remove_new_terms(package_root):
            path = package_root / "README.md"
            text = path.read_text(encoding="utf-8")
            old = "for the 16 high-leverage terms"
            self.assertIn(old, text)
            path.write_text(
                text.replace(old, "for the 12 high-leverage terms", 1),
                encoding="utf-8",
            )

        result = self.run_checker(remove_new_terms)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("README.md: README English term list count is 12, canonical count is 16", result.stdout)
        self.assertIn("term count mismatch", result.stdout)
        self.assertIn("terminology consistency", result.stdout)
        self.assertNotIn("cannot read", result.stdout)
        self.assertNotIn("missing", result.stdout.lower())


if __name__ == "__main__":
    unittest.main()

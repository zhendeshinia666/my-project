import io
import json
import shutil
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEMP_ROOT = PROJECT_ROOT / ".tmp-tests"
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from repo_health_checker.cli import main


def make_case_dir(name: str) -> Path:
    root = TEMP_ROOT / name
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    return root


class CliTests(unittest.TestCase):
    def setUp(self):
        TEMP_ROOT.mkdir(exist_ok=True)

    def test_json_output(self):
        root = make_case_dir("cli_json_output")
        (root / "README.md").write_text("## Usage\n", encoding="utf-8")

        output = io.StringIO()
        with redirect_stdout(output):
            exit_code = main([str(root), "--json"])

        payload = json.loads(output.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertIn("score", payload)
        self.assertIn("results", payload)

    def test_missing_path_returns_error_code(self):
        error = io.StringIO()
        with redirect_stderr(error):
            exit_code = main(["does-not-exist"])

        self.assertEqual(exit_code, 2)


if __name__ == "__main__":
    unittest.main()

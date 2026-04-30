import shutil
import unittest
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEMP_ROOT = PROJECT_ROOT / ".tmp-tests"
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from repo_health_checker.checks import analyze_repository


def make_case_dir(name: str) -> Path:
    root = TEMP_ROOT / name
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    return root


class AnalyzeRepositoryTests(unittest.TestCase):
    def setUp(self):
        TEMP_ROOT.mkdir(exist_ok=True)

    def test_scores_complete_repository(self):
        root = make_case_dir("complete_repository")
        (root / "README.md").write_text("## Installation\n\n## Usage\n", encoding="utf-8")
        (root / "LICENSE").write_text("MIT\n", encoding="utf-8")
        (root / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
        (root / "pyproject.toml").write_text("[project]\nname = 'demo'\n", encoding="utf-8")
        (root / "tests").mkdir()
        (root / ".github" / "workflows").mkdir(parents=True)
        (root / ".github" / "workflows" / "ci.yml").write_text("name: CI\n", encoding="utf-8")
        (root / "CONTRIBUTING.md").write_text("# Contributing\n", encoding="utf-8")

        report = analyze_repository(root)

        self.assertEqual(report.score, 100)
        self.assertEqual(report.max_score, 100)
        self.assertTrue(all(result.status == "pass" for result in report.results))

    def test_readme_missing_is_failure(self):
        root = make_case_dir("readme_missing")
        report = analyze_repository(root)
        readme = next(result for result in report.results if result.id == "readme")

        self.assertEqual(readme.status, "fail")
        self.assertEqual(readme.points, 0)

    def test_readme_without_usage_is_warning(self):
        root = make_case_dir("readme_without_usage")
        (root / "README.md").write_text("# Demo\n\nA small demo.\n", encoding="utf-8")

        report = analyze_repository(root)
        readme_usage = next(result for result in report.results if result.id == "readme_usage")

        self.assertEqual(readme_usage.status, "warn")


if __name__ == "__main__":
    unittest.main()

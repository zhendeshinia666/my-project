from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path


PASS = "pass"
WARN = "warn"
FAIL = "fail"


@dataclass(frozen=True)
class CheckResult:
    id: str
    title: str
    status: str
    message: str
    points: int
    max_points: int

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class HealthReport:
    path: str
    score: int
    max_score: int
    results: list[CheckResult]

    def to_dict(self) -> dict[str, object]:
        return {
            "path": self.path,
            "score": self.score,
            "max_score": self.max_score,
            "results": [result.to_dict() for result in self.results],
        }


def analyze_repository(path: str | Path) -> HealthReport:
    root = Path(path).expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Path does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {root}")

    results = [
        check_readme_exists(root),
        check_license_exists(root),
        check_gitignore_exists(root),
        check_package_metadata_exists(root),
        check_tests_exist(root),
        check_github_actions_exist(root),
        check_readme_has_usage_info(root),
        check_contribution_hints_exist(root),
    ]
    score = sum(result.points for result in results)
    max_score = sum(result.max_points for result in results)
    return HealthReport(str(root), score, max_score, results)


def pass_result(check_id: str, title: str, message: str, max_points: int) -> CheckResult:
    return CheckResult(check_id, title, PASS, message, max_points, max_points)


def warn_result(check_id: str, title: str, message: str, max_points: int) -> CheckResult:
    return CheckResult(check_id, title, WARN, message, 0, max_points)


def fail_result(check_id: str, title: str, message: str, max_points: int) -> CheckResult:
    return CheckResult(check_id, title, FAIL, message, 0, max_points)


def find_first_existing(root: Path, names: list[str]) -> Path | None:
    for name in names:
        candidate = root / name
        if candidate.exists():
            return candidate
    return None


def check_readme_exists(root: Path) -> CheckResult:
    found = find_first_existing(root, ["README.md", "README.rst", "README.txt", "readme.md"])
    if found:
        return pass_result("readme", "README exists", f"{found.name} was found.", 20)
    return fail_result("readme", "README exists", "Add a README.md that explains what the project does.", 20)


def check_license_exists(root: Path) -> CheckResult:
    found = find_first_existing(root, ["LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"])
    if found:
        return pass_result("license", "License exists", f"{found.name} was found.", 10)
    return warn_result("license", "License exists", "Add a LICENSE file so users know how they can use the project.", 10)


def check_gitignore_exists(root: Path) -> CheckResult:
    if (root / ".gitignore").exists():
        return pass_result("gitignore", ".gitignore exists", ".gitignore was found.", 8)
    return warn_result("gitignore", ".gitignore exists", "Add a .gitignore to keep generated files out of git.", 8)


def check_package_metadata_exists(root: Path) -> CheckResult:
    manifests = [
        "pyproject.toml",
        "setup.py",
        "package.json",
        "Cargo.toml",
        "go.mod",
        "requirements.txt",
    ]
    found = find_first_existing(root, manifests)
    if found:
        return pass_result("package_metadata", "Package metadata exists", f"{found.name} was found.", 12)
    return warn_result("package_metadata", "Package metadata exists", "Add package metadata such as pyproject.toml, package.json, go.mod, or Cargo.toml.", 12)


def check_tests_exist(root: Path) -> CheckResult:
    if (root / "tests").is_dir():
        return pass_result("tests", "Tests exist", "tests/ directory was found.", 12)

    test_files = list(root.glob("test_*.py")) + list(root.glob("*_test.py"))
    if test_files:
        return pass_result("tests", "Tests exist", f"{test_files[0].name} was found.", 12)

    return warn_result("tests", "Tests exist", "Add a tests/ directory or test files.", 12)


def check_github_actions_exist(root: Path) -> CheckResult:
    workflow_dir = root / ".github" / "workflows"
    has_workflow = workflow_dir.is_dir() and (
        any(workflow_dir.glob("*.yml")) or any(workflow_dir.glob("*.yaml"))
    )
    if has_workflow:
        return pass_result("github_actions", "GitHub Actions exist", ".github/workflows contains a workflow file.", 10)
    return warn_result("github_actions", "GitHub Actions exist", "Add a workflow under .github/workflows/.", 10)


def check_readme_has_usage_info(root: Path) -> CheckResult:
    readme = find_first_existing(root, ["README.md", "README.rst", "README.txt", "readme.md"])
    if not readme:
        return fail_result("readme_usage", "README has usage info", "README is missing, so usage information could not be checked.", 18)

    text = readme.read_text(encoding="utf-8", errors="ignore").lower()
    keywords = ["usage", "installation", "install", "quick start", "example", "getting started"]
    if any(keyword in text for keyword in keywords):
        return pass_result("readme_usage", "README has usage info", "README explains how to install or use the project.", 18)
    return warn_result("readme_usage", "README has usage info", "Add installation, usage, or example sections to the README.", 18)


def check_contribution_hints_exist(root: Path) -> CheckResult:
    contribution_files = [
        "CONTRIBUTING.md",
        "CONTRIBUTING.rst",
        ".github/CONTRIBUTING.md",
        ".github/ISSUE_TEMPLATE.md",
    ]
    found = find_first_existing(root, contribution_files)
    issue_template_dir = root / ".github" / "ISSUE_TEMPLATE"
    if found or issue_template_dir.is_dir():
        name = found.name if found else ".github/ISSUE_TEMPLATE"
        return pass_result("contribution_hints", "Contribution hints exist", f"{name} was found.", 10)
    return warn_result("contribution_hints", "Contribution hints exist", "Add CONTRIBUTING.md or issue templates.", 10)

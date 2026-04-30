from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .checks import HealthReport, analyze_repository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repo-health",
        description="Check whether a local repository has healthy open source project basics.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Repository path to check. Defaults to the current directory.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print the report as JSON.",
    )
    return parser


def format_text_report(report: HealthReport) -> str:
    lines = [
        f"Repo Health Score: {report.score}/{report.max_score}",
        f"Path: {report.path}",
        "",
    ]

    for result in report.results:
        status = result.status.upper()
        lines.append(f"{status:<4} {result.title:<28} {result.message}")

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        report = analyze_repository(Path(args.path))
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(format_text_report(report))
    return 0


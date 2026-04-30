# repo-health-checker

A small command line tool that checks whether a local repository has the basic files and structure people expect from a healthy open source project.

## Features

- Scores a repository from 0 to 100
- Checks README, license, gitignore, tests, package metadata, GitHub Actions, and contribution hints
- Prints a human-readable report
- Supports JSON output for scripts
- Uses only the Python standard library

## Installation

Clone this repository, then install it in editable mode:

```bash
python -m pip install -e .
repo-health .
```

## Usage

Check the current directory:

```bash
repo-health .
```

Check another project:

```bash
repo-health C:\path\to\another-project
```

Print JSON:

```bash
repo-health . --json
```

Example output:

```text
Repo Health Score: 70/100

PASS README exists              README.md was found.
WARN License exists             Add a LICENSE file so users know how they can use the project.
PASS .gitignore exists          .gitignore was found.
WARN Tests exist                Add a tests/ directory or test files.
PASS Package metadata exists    pyproject.toml was found.
WARN GitHub Actions exist       Add a workflow under .github/workflows/.
PASS README has usage info      README explains how to install or use the project.
WARN Contribution hints exist   Add CONTRIBUTING.md or issue templates.
```

## Development

Run tests:

```bash
python -m unittest discover -s tests
```

## Roadmap

- Add configurable checks
- Add broken README link detection
- Add GitHub repository checks
- Add a GitHub Action mode

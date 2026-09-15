# Cruft Python Template Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Cookiecutter/Cruft template that generates uv-based Python projects following the conventions of platform-connectors and jira2confluence-gantt.

**Architecture:** A standard Cookiecutter layout: `cookiecutter.json` defines the variables, `{{cookiecutter.project_slug}}/` holds the templated project, `hooks/post_gen_project.py` removes CLI files when disabled. There is no unit-test suite for the template itself; each task is verified by generating a project and asserting on the output (structure, then `uv sync` / `pytest` / `uv build` / `pre-commit`).

**Tech Stack:** Cookiecutter/Cruft (Jinja2 templating), uv + `uv_build` backend, Ruff, pytest, Commitizen, pre-commit, mise, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-09-15-cruft-python-template-design.md`

## Global Constraints

- Template variables and defaults: `project_name="My Project"`, `author_name="Christophe Le Douarec"`, `author_email="ledouarec@gmail.com"`, `github_username="cledouarec"`, `python_version="3.14"`, `cli` choice `["no", "yes"]` (first item = default).
- Generated projects use uv only — no Poetry reference may survive anywhere.
- `requires-python = ">={{ cookiecutter.python_version }}"`; Ruff `target-version` derived from it (`py314` by default).
- Ruff: `select = ["ALL"]`, `ignore = []` (empty on purpose — projects add their own), `preview = true`, `line-length = 79`, Google docstrings, per-file-ignores `tests/*` = `["INP001", "S101"]`.
- License: Apache-2.0, fixed (SPDX `license = "Apache-2.0"` in pyproject, full text in `LICENSE`).
- Dev dependencies: `coverage`, `pre-commit`, `pytest`, `pytest-cov`, `ruff` only (no pylint, no pytest-asyncio).
- All generated example code (package, CLI, tests) must pass `ruff check` and `ruff format --check` with the config above: full type annotations and Google docstrings everywhere.
- Generated GitHub workflow files must escape GitHub's `${{ }}` expressions from Jinja with `{% raw %}…{% endraw %}`.
- Commit messages in this repo follow conventional commits (`feat:`, `docs:`, `chore:`…).
- Verification output directory: use the session scratchpad, referred to below as `$OUT` (e.g. `OUT=<scratchpad>/gen`). Always pass `-f` to cookiecutter to allow regeneration.

---

### Task 1: Template skeleton — cookiecutter.json + generated README

**Files:**
- Create: `cookiecutter.json`
- Create: `{{cookiecutter.project_slug}}/README.md`

**Interfaces:**
- Produces: the variable set every later file relies on: `project_name`, `project_slug`, `package_name`, `project_description`, `author_name`, `author_email`, `github_username`, `python_version`, `cli`.

- [ ] **Step 1: Write `cookiecutter.json`**

```json
{
    "project_name": "My Project",
    "project_slug": "{{ cookiecutter.project_name.lower().replace(' ', '-').replace('_', '-') }}",
    "package_name": "{{ cookiecutter.project_slug.replace('-', '_') }}",
    "project_description": "A short description of the project.",
    "author_name": "Christophe Le Douarec",
    "author_email": "ledouarec@gmail.com",
    "github_username": "cledouarec",
    "python_version": "3.14",
    "cli": ["no", "yes"]
}
```

- [ ] **Step 2: Write `{{cookiecutter.project_slug}}/README.md`**

```markdown
# {{ cookiecutter.project_name }}

## Overview

{{ cookiecutter.project_description }}

## Installation

The package can be installed from the repository with
[uv](https://docs.astral.sh/uv/):

```bash
uv add git+https://github.com/{{ cookiecutter.github_username }}/{{ cookiecutter.project_slug }}
```

## Usage
{% if cookiecutter.cli == "yes" %}
Run the command line interface:

```bash
{{ cookiecutter.project_slug }} --version
```
{% else %}
```python
import {{ cookiecutter.package_name }}
```
{% endif %}
## Contribution

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.
```

Note: nested code fences inside this plan — in the real file the outer fence
does not exist; copy the content exactly, including the inner ```bash fences.

- [ ] **Step 3: Verify generation fails before / works now**

Run: `uvx cookiecutter . --no-input -f -o "$OUT"`
Expected: exit 0; `$OUT/my-project/README.md` exists.

Run: `grep -c "My Project" "$OUT/my-project/README.md" && ! grep -rn "{{" "$OUT/my-project/"`
Expected: at least 1 occurrence rendered; no Jinja residue.

- [ ] **Step 4: Commit**

```bash
git add cookiecutter.json "{{cookiecutter.project_slug}}/README.md"
git commit -m "feat: add cookiecutter skeleton with variables and README"
```

---

### Task 2: Package sources, tests, and post-generation hook

**Files:**
- Create: `{{cookiecutter.project_slug}}/src/{{cookiecutter.package_name}}/__init__.py`
- Create: `{{cookiecutter.project_slug}}/src/{{cookiecutter.package_name}}/cli.py`
- Create: `{{cookiecutter.project_slug}}/src/{{cookiecutter.package_name}}/__main__.py`
- Create: `{{cookiecutter.project_slug}}/tests/__init__.py`
- Create: `{{cookiecutter.project_slug}}/tests/test_version.py`
- Create: `{{cookiecutter.project_slug}}/tests/test_cli.py`
- Create: `hooks/post_gen_project.py`

**Interfaces:**
- Consumes: template variables from Task 1.
- Produces: `__version__: Final[str] = "0.1.0"` in `__init__.py` (referenced by Commitizen `version_files` in Task 3); `main(argv: list[str] | None = None) -> int` in `cli.py` (referenced by `[project.scripts]` in Task 3 as `{{ cookiecutter.package_name }}.cli:main`).

- [ ] **Step 1: Write `src/{{cookiecutter.package_name}}/__init__.py`**

```python
"""{{ cookiecutter.project_name }}.

{{ cookiecutter.project_description }}
"""

from typing import Final

__version__: Final[str] = "0.1.0"
```

- [ ] **Step 2: Write `src/{{cookiecutter.package_name}}/cli.py`**

```python
"""Command line interface for {{ cookiecutter.project_name }}."""

import argparse

from {{ cookiecutter.package_name }} import __version__


def main(argv: list[str] | None = None) -> int:
    """Run the {{ cookiecutter.project_slug }} command line interface.

    Args:
        argv: Command line arguments, or ``None`` to use ``sys.argv``.

    Returns:
        The process exit code.
    """
    parser = argparse.ArgumentParser(
        prog="{{ cookiecutter.project_slug }}",
        description="{{ cookiecutter.project_description }}",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=__version__,
    )
    parser.parse_args(argv)
    return 0
```

- [ ] **Step 3: Write `src/{{cookiecutter.package_name}}/__main__.py`**

```python
"""Entry point for ``python -m {{ cookiecutter.package_name }}``."""

import sys

from {{ cookiecutter.package_name }}.cli import main

if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 4: Write `tests/__init__.py`**

```python
"""Unit tests for {{ cookiecutter.project_name }}."""
```

- [ ] **Step 5: Write `tests/test_version.py`**

```python
"""Tests for the package metadata."""

import re

from {{ cookiecutter.package_name }} import __version__


def test_version_is_semantic() -> None:
    """The package exposes an ``X.Y.Z`` version string."""
    assert re.fullmatch(r"\d+\.\d+\.\d+", __version__)
```

- [ ] **Step 6: Write `tests/test_cli.py`**

```python
"""Tests for the command line interface."""

import pytest

from {{ cookiecutter.package_name }}.cli import main


def test_main_without_arguments_succeeds() -> None:
    """Running the CLI without arguments returns a success exit code."""
    assert main([]) == 0


def test_version_flag_exits() -> None:
    """The ``--version`` flag prints the version and exits."""
    with pytest.raises(SystemExit):
        main(["--version"])
```

- [ ] **Step 7: Write `hooks/post_gen_project.py`**

```python
"""Post-generation hook removing CLI files when the CLI is disabled."""

from pathlib import Path

CLI_ONLY_FILES = (
    Path("src/{{ cookiecutter.package_name }}/cli.py"),
    Path("src/{{ cookiecutter.package_name }}/__main__.py"),
    Path("tests/test_cli.py"),
)

if "{{ cookiecutter.cli }}" == "no":
    for file in CLI_ONLY_FILES:
        file.unlink()
```

- [ ] **Step 8: Verify both variants**

Run:
```bash
uvx cookiecutter . --no-input -f -o "$OUT"
test -f "$OUT/my-project/src/my_project/__init__.py"
test ! -e "$OUT/my-project/src/my_project/cli.py"
test ! -e "$OUT/my-project/src/my_project/__main__.py"
test ! -e "$OUT/my-project/tests/test_cli.py"
test -f "$OUT/my-project/tests/test_version.py"
uvx cookiecutter . --no-input -f -o "$OUT" cli=yes project_name="My Cli App"
test -f "$OUT/my-cli-app/src/my_cli_app/cli.py"
test -f "$OUT/my-cli-app/src/my_cli_app/__main__.py"
test -f "$OUT/my-cli-app/tests/test_cli.py"
! grep -rn "{{" "$OUT/my-project/src" "$OUT/my-cli-app/src"
```
Expected: every `test` passes (exit 0), no Jinja residue.

- [ ] **Step 9: Commit**

```bash
git add hooks "{{cookiecutter.project_slug}}/src" "{{cookiecutter.project_slug}}/tests"
git commit -m "feat: add package sources, tests and conditional CLI hook"
```

---

### Task 3: pyproject.toml (uv) and generated mise.toml

**Files:**
- Create: `{{cookiecutter.project_slug}}/pyproject.toml`
- Create: `{{cookiecutter.project_slug}}/mise.toml`

**Interfaces:**
- Consumes: `main` from `{{ cookiecutter.package_name }}.cli` (Task 2), `__version__` location (Task 2).
- Produces: `[dependency-groups] dev` (used by CI `uv sync` in Task 6 and pre-commit in Task 4).

- [ ] **Step 1: Check the current uv version for the build-backend bound**

Run: `uv --version`
Use the current minor for the `uv_build` requirement below: for uv `0.9.x`
keep `uv_build>=0.9.0,<0.10.0`; for a newer minor, widen the upper bound to
the next minor accordingly.

- [ ] **Step 2: Write `{{cookiecutter.project_slug}}/pyproject.toml`**

```toml
[project]
name = "{{ cookiecutter.project_slug }}"
version = "0.1.0"
description = "{{ cookiecutter.project_description }}"
authors = [
    { name = "{{ cookiecutter.author_name }}", email = "{{ cookiecutter.author_email }}" },
]
readme = "README.md"
license = "Apache-2.0"
license-files = ["LICENSE"]
requires-python = ">={{ cookiecutter.python_version }}"
classifiers = [
    "Programming Language :: Python :: 3 :: Only",
    "Operating System :: OS Independent",
]
dependencies = []
{%- if cookiecutter.cli == "yes" %}

[project.scripts]
{{ cookiecutter.project_slug }} = "{{ cookiecutter.package_name }}.cli:main"
{%- endif %}

[project.urls]
Repository = "https://github.com/{{ cookiecutter.github_username }}/{{ cookiecutter.project_slug }}"

[dependency-groups]
dev = [
    "coverage>=7.6",
    "pre-commit>=4.5",
    "pytest>=9.0",
    "pytest-cov>=7.0",
    "ruff>=0.14",
]

[build-system]
requires = ["uv_build>=0.9.0,<0.10.0"]
build-backend = "uv_build"

[tool.commitizen]
name = "cz_conventional_commits"
version = "0.1.0"
version_files = [
    "src/{{ cookiecutter.package_name }}/__init__.py:__version__",
    "pyproject.toml:^version",
]
style = [
    ["qmark", "fg:#ff9d00 bold"],
    ["question", "bold"],
    ["answer", "fg:#ff9d00 bold"],
    ["pointer", "fg:#ff9d00 bold"],
    ["highlighted", "fg:#ff9d00 bold"],
    ["selected", "fg:#cc5454"],
    ["separator", "fg:#cc5454"],
    ["instruction", ""],
    ["text", ""],
    ["disabled", "fg:#858585 italic"]
]

[tool.ruff]
target-version = "py{{ cookiecutter.python_version.replace('.', '') }}"
line-length = 79

[tool.ruff.format]
docstring-code-format = true
docstring-code-line-length = 79

[tool.ruff.lint]
preview = true
select = ["ALL"]
ignore = []

[tool.ruff.lint.pydocstyle]
convention = "google"

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["INP001", "S101"]
```

Note: `uv_build` finds `src/{{ package_name }}` automatically because the
normalized project name (`my-project` → `my_project`) equals `package_name`
by construction of the variables in Task 1.

- [ ] **Step 3: Write `{{cookiecutter.project_slug}}/mise.toml`**

```toml
[tools]
python = "{{ cookiecutter.python_version }}"
uv = "latest"
```

- [ ] **Step 4: Verify — sync, tests and build must pass in both variants**

Run:
```bash
uvx cookiecutter . --no-input -f -o "$OUT"
uvx cookiecutter . --no-input -f -o "$OUT" cli=yes project_name="My Cli App"
for p in "$OUT/my-project" "$OUT/my-cli-app"; do
  (cd "$p" && uv sync && uv run pytest && uv build)
done
(cd "$OUT/my-cli-app" && uv run my-cli-app --version)
```
Expected: exit 0 everywhere; pytest reports 1 test in my-project, 3 in
my-cli-app; `dist/` contains a `.whl` and a `.tar.gz`; the console script
prints `0.1.0`. (uv downloads Python {{python_version}} automatically if
missing.)

- [ ] **Step 5: Commit**

```bash
git add "{{cookiecutter.project_slug}}/pyproject.toml" "{{cookiecutter.project_slug}}/mise.toml"
git commit -m "feat: add uv-based pyproject and mise config to generated project"
```

---

### Task 4: Quality tooling — pre-commit config and .gitignore

**Files:**
- Create: `{{cookiecutter.project_slug}}/.pre-commit-config.yaml`
- Create: `{{cookiecutter.project_slug}}/.gitignore`

**Interfaces:**
- Consumes: Ruff config and dev group from Task 3.
- Produces: the `pre-commit run --all-files` gate used by `lint.yaml` in Task 6.

- [ ] **Step 1: Find the current tags for the hook repos**

Run:
```bash
git ls-remote --tags --sort=-v:refname https://github.com/astral-sh/uv-pre-commit | head -3
git ls-remote --tags --sort=-v:refname https://github.com/astral-sh/ruff-pre-commit | head -3
git ls-remote --tags --sort=-v:refname https://github.com/commitizen-tools/commitizen | head -3
```
Use the latest stable tag of each as `rev` below (the values shown are the
minimums known from the reference projects).

- [ ] **Step 2: Write `{{cookiecutter.project_slug}}/.pre-commit-config.yaml`**

```yaml
repos:
  - repo: https://github.com/astral-sh/uv-pre-commit
    rev: 0.9.5
    hooks:
      - id: uv-lock
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.14.10
    hooks:
      - id: ruff
        args: [ --fix ]
      - id: ruff-format
  - repo: https://github.com/commitizen-tools/commitizen
    rev: v4.10.1
    hooks:
      - id: commitizen
```

- [ ] **Step 3: Write `{{cookiecutter.project_slug}}/.gitignore`**

```gitignore
# Byte-compiled files
__pycache__/
*.py[cod]

# Virtual environment
.venv/

# Distribution
build/
dist/
*.egg-info/

# Test and coverage
.pytest_cache/
.coverage
coverage.xml
htmlcov/

# Tooling caches
.ruff_cache/
.mise.local.toml

# Editors
.idea/
.vscode/
```

- [ ] **Step 4: Verify pre-commit passes on a generated project**

Run:
```bash
uvx cookiecutter . --no-input -f -o "$OUT" cli=yes project_name="My Cli App"
cd "$OUT/my-cli-app"
git init -q && git add -A
uv sync
uv run pre-commit run --all-files
```
Expected: `uv-lock`, `ruff`, `ruff-format` all pass (commitizen only runs at
commit-msg stage, it is skipped here). If Ruff fails on generated code, fix
the template sources (Task 2 files), not the generated copy.

- [ ] **Step 5: Commit**

```bash
git add "{{cookiecutter.project_slug}}/.pre-commit-config.yaml" "{{cookiecutter.project_slug}}/.gitignore"
git commit -m "feat: add pre-commit config and gitignore to generated project"
```

---

### Task 5: Community files — CONTRIBUTING, CHANGELOG, CODE_OF_CONDUCT, LICENSE

**Files:**
- Create: `{{cookiecutter.project_slug}}/CONTRIBUTING.md`
- Create: `{{cookiecutter.project_slug}}/CHANGELOG.md`
- Create: `{{cookiecutter.project_slug}}/CODE_OF_CONDUCT.md`
- Create: `{{cookiecutter.project_slug}}/LICENSE`

**Interfaces:**
- Consumes: template variables from Task 1.
- Produces: `LICENSE` file referenced by `license-files` in `pyproject.toml` (Task 3).

- [ ] **Step 1: Fetch the Apache-2.0 license text**

Run:
```bash
curl -fsSL https://www.apache.org/licenses/LICENSE-2.0.txt -o "{{cookiecutter.project_slug}}/LICENSE"
head -2 "{{cookiecutter.project_slug}}/LICENSE"
```
Expected: file starts with the Apache License 2.0 header.

- [ ] **Step 2: Fetch the Contributor Covenant code of conduct**

Reuse the one from the reference project (identical content, contact email
templated):

```bash
git clone --depth 1 https://github.com/cledouarec/platform-connectors "$OUT/ref-pc" 2>/dev/null || true
cp "$OUT/ref-pc/CODE_OF_CONDUCT.md" "{{cookiecutter.project_slug}}/CODE_OF_CONDUCT.md"
```

Then replace any hard-coded contact email in the copied file with
`{{ cookiecutter.author_email }}` (check with `grep -n "@" CODE_OF_CONDUCT.md`).

- [ ] **Step 3: Write `{{cookiecutter.project_slug}}/CHANGELOG.md`**

```markdown
# Changelog

All notable changes to this project are documented in this file.

The changelog is generated by [Commitizen](https://commitizen-tools.github.io/commitizen/)
from the conventional commit history.
```

- [ ] **Step 4: Write `{{cookiecutter.project_slug}}/CONTRIBUTING.md`**

```markdown
# Contribution guidelines

## Reporting issues

Report bugs and feature requests through the
[issue tracker](https://github.com/{{ cookiecutter.github_username }}/{{ cookiecutter.project_slug }}/issues).
Before opening a new issue, check that it has not already been reported.

## Pull requests

- Create a dedicated branch from `main`.
- Keep changes focused: one topic per pull request.
- Make sure `uv run pytest` and `uv run pre-commit run --all-files` pass
  before submitting.

## Commit Message Format

This project follows the
[Conventional Commits](https://www.conventionalcommits.org/) specification,
enforced by [Commitizen](https://commitizen-tools.github.io/commitizen/).

### Commit Message Header

```text
<type>(<scope>): <short summary>
```

#### Type

| Type       | Description                                        |
| ---------- | -------------------------------------------------- |
| `feat`     | A new feature                                      |
| `fix`      | A bug fix                                          |
| `docs`     | Documentation only changes                         |
| `style`    | Formatting changes without code meaning            |
| `refactor` | A change that neither fixes a bug nor adds a feature |
| `perf`     | A change that improves performance                 |
| `test`     | Adding or correcting tests                         |
| `build`    | Changes to the build system or dependencies        |
| `ci`       | Changes to CI configuration                        |
| `chore`    | Other changes that don't modify src or test files  |

### Updating the changelog

The changelog is generated automatically by Commitizen from the commit
history during the release workflow — do not edit it by hand.

## Developing

### Set up

Install [mise](https://mise.jdx.dev/), then from the repository root:

```bash
mise install                # installs Python {{ cookiecutter.python_version }} and uv
uv sync                     # creates .venv and installs all dependencies
uv run pre-commit install   # installs the git hooks
```

Run the test suite:

```bash
uv run pytest
```
```

Note on nested fences: same as Task 1 — copy the content verbatim, the
inner fences are part of the file.

- [ ] **Step 5: Verify rendering**

Run:
```bash
uvx cookiecutter . --no-input -f -o "$OUT"
grep -n "my-project" "$OUT/my-project/CONTRIBUTING.md"
! grep -rn "{{ cookiecutter" "$OUT/my-project/"
```
Expected: URLs rendered with the slug; no Jinja residue anywhere.

- [ ] **Step 6: Commit**

```bash
git add "{{cookiecutter.project_slug}}/CONTRIBUTING.md" "{{cookiecutter.project_slug}}/CHANGELOG.md" "{{cookiecutter.project_slug}}/CODE_OF_CONDUCT.md" "{{cookiecutter.project_slug}}/LICENSE"
git commit -m "feat: add community files to generated project"
```

---

### Task 6: GitHub Actions workflows and issue templates

**Files:**
- Create: `{{cookiecutter.project_slug}}/.github/workflows/lint.yaml`
- Create: `{{cookiecutter.project_slug}}/.github/workflows/test.yaml`
- Create: `{{cookiecutter.project_slug}}/.github/workflows/release.yaml`
- Create: `{{cookiecutter.project_slug}}/.github/workflows/publish.yaml`
- Create: `{{cookiecutter.project_slug}}/.github/ISSUE_TEMPLATE/bug_report.md`
- Create: `{{cookiecutter.project_slug}}/.github/ISSUE_TEMPLATE/feature_request.md`
- Create: `{{cookiecutter.project_slug}}/.github/ISSUE_TEMPLATE/config.yml`

**Interfaces:**
- Consumes: dev group (Task 3), pre-commit gate (Task 4), `python_version` variable.
- Produces: nothing consumed by later tasks.

GitHub `${{ … }}` expressions MUST be wrapped in `{% raw %}…{% endraw %}` so
Jinja leaves them intact — this applies to `release.yaml` (wrap the whole
file) and the `matrix`/`secrets` references below.

- [ ] **Step 1: Write `lint.yaml`**

```yaml
name: Lint

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  lint:
    name: Lint
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v4
    - name: Install uv
      uses: astral-sh/setup-uv@v6
      with:
        python-version: "{{ cookiecutter.python_version }}"
    - name: Install project
      run: uv sync
    - name: Run linters
      run: uv run pre-commit run --all-files
```

- [ ] **Step 2: Write `test.yaml`**

```yaml
name: Unit tests

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  tests:
    name: Unit tests
    runs-on: {% raw %}${{ matrix.os }}{% endraw %}
    strategy:
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
    defaults:
      run:
        shell: bash

    steps:
    - uses: actions/checkout@v4
    - name: Install uv
      uses: astral-sh/setup-uv@v6
      with:
        python-version: "{{ cookiecutter.python_version }}"
    - name: Install project
      run: uv sync
    - name: Run tests
      run: uv run pytest
```

- [ ] **Step 3: Write `release.yaml`**

The commitizen bump workflow is independent of the package manager: copy it
verbatim from jira2confluence-gantt, wrapped in a single raw block. Full
content:

```yaml
{% raw %}name: Bump version

on:
  push:
    branches: [ main ]

jobs:
  bump-version:
    if: "!startsWith(github.event.head_commit.message, 'bump:')"
    name: "Bump version and create changelog with commitizen"
    runs-on: ubuntu-latest
    steps:
    - name: Check out
      uses: actions/checkout@v4
      with:
        fetch-depth: 0
        token: '${{ secrets.PERSONAL_ACCESS_TOKEN }}'
    - name: Create bump and changelog
      uses: commitizen-tools/commitizen-action@master
      with:
        github_token: ${{ secrets.PERSONAL_ACCESS_TOKEN }}
        changelog_increment_filename: body.md
    - name: Release
      uses: softprops/action-gh-release@v1
      with:
        body_path: "body.md"
        tag_name: ${{ env.REVISION }}
      env:
        GITHUB_TOKEN: ${{ secrets.PERSONAL_ACCESS_TOKEN }}{% endraw %}
```

- [ ] **Step 4: Write `publish.yaml`**

```yaml
name: Upload Python Package

on:
  push:
    tags:
      - '*'

jobs:
  publish:
    name: Publish package
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v4
    - name: Install uv
      uses: astral-sh/setup-uv@v6
      with:
        python-version: "{{ cookiecutter.python_version }}"
    - name: Build package
      run: uv build
    - name: Publish to PyPI
      env:
        UV_PUBLISH_TOKEN: {% raw %}${{ secrets.PYPI_API_TOKEN }}{% endraw %}
      run: uv publish
```

- [ ] **Step 5: Copy the issue templates**

Copy the three files from the reference clone (content is generic, no
templating needed):

```bash
git clone --depth 1 https://github.com/cledouarec/jira2confluence-gantt "$OUT/ref-j2c" 2>/dev/null || true
mkdir -p "{{cookiecutter.project_slug}}/.github/ISSUE_TEMPLATE"
cp "$OUT/ref-j2c/.github/ISSUE_TEMPLATE/"* "{{cookiecutter.project_slug}}/.github/ISSUE_TEMPLATE/"
```

Check the copied files for `{{` sequences (`grep -rn "{{" .github/ISSUE_TEMPLATE/`);
if any exist, wrap them in `{% raw %}…{% endraw %}`.

- [ ] **Step 6: Verify workflows render to valid YAML**

Run:
```bash
uvx cookiecutter . --no-input -f -o "$OUT"
for f in "$OUT/my-project/.github/workflows/"*.yaml; do
  uv run --with pyyaml python -c "import sys, yaml; yaml.safe_load(open(sys.argv[1])); print('OK', sys.argv[1])" "$f"
done
grep -n 'secrets.PERSONAL_ACCESS_TOKEN' "$OUT/my-project/.github/workflows/release.yaml"
grep -n '3.14' "$OUT/my-project/.github/workflows/test.yaml"
```
Expected: `OK` for the 4 files; `${{ secrets… }}` preserved verbatim;
python-version rendered.

- [ ] **Step 7: Commit**

```bash
git add "{{cookiecutter.project_slug}}/.github"
git commit -m "feat: add uv-based github workflows and issue templates"
```

---

### Task 7: Template root — mise.toml and README

**Files:**
- Create: `mise.toml`
- Create: `README.md`

**Interfaces:**
- Consumes: nothing.
- Produces: `mise run create` task documented in README.

- [ ] **Step 1: Write root `mise.toml`**

```toml
[tools]
python = "latest"
uv = "latest"
"pipx:cruft" = "latest"

[tasks.create]
description = "Create a new project from this template"
run = "cruft create https://github.com/cledouarec/template-python"
```

- [ ] **Step 2: Write root `README.md`**

```markdown
# Python project template

Cookiecutter/[Cruft](https://cruft.github.io/cruft/) template for Python
projects managed with [uv](https://docs.astral.sh/uv/).

## Features

- uv project management with the `uv_build` backend and a `src/` layout
- Ruff lint (`select = ["ALL"]`) and format, line length 79, Google docstrings
- pytest with coverage
- pre-commit hooks: uv-lock, ruff, commitizen
- Commitizen conventional commits with automated version bump and changelog
- GitHub Actions: lint, unit tests (Linux/macOS/Windows), release, publish
- mise to pin the Python and uv versions
- Optional CLI entry point (`cli` variable)

## Usage

Install [mise](https://mise.jdx.dev/), then:

```bash
mise install      # installs python, uv and cruft
mise run create   # generates a new project from this template
```

Or directly with cruft:

```bash
cruft create https://github.com/cledouarec/template-python
```

## Updating a generated project

When the template evolves, resynchronize a generated project with:

```bash
cruft update
```

## Template variables

| Variable | Description |
| --- | --- |
| `project_name` | Human-readable project name |
| `project_slug` | Repository and package distribution name (derived) |
| `package_name` | Importable package name under `src/` (derived) |
| `project_description` | One-line description |
| `author_name` / `author_email` | Author metadata |
| `github_username` | GitHub account for repository URLs |
| `python_version` | Minimum Python version (default: latest stable) |
| `cli` | `yes` to generate a console entry point |
```

- [ ] **Step 3: Verify mise config parses**

Run: `mise ls 2>/dev/null || uvx --from toml-cli toml get --toml-path mise.toml tools`
Expected: no parse error (if mise is not installed locally, the toml parse
fallback validates the syntax).

- [ ] **Step 4: Commit**

```bash
git add mise.toml README.md
git commit -m "docs: add template usage README and root mise config"
```

---

### Task 8: End-to-end validation with cruft

**Files:**
- Modify: none (validation only; fixes go to the files of earlier tasks).

**Interfaces:**
- Consumes: everything.

- [ ] **Step 1: Generate both variants with cruft (not cookiecutter)**

cruft requires a committed git repository — all prior tasks are committed at
this point.

```bash
rm -rf "$OUT/e2e" && mkdir -p "$OUT/e2e" && cd "$OUT/e2e"
uvx cruft create /home/kriska/Projects/template-python --no-input
uvx cruft create /home/kriska/Projects/template-python --no-input \
  --extra-context '{"project_name": "My Cli App", "cli": "yes"}'
test -f my-project/.cruft.json && test -f my-cli-app/.cruft.json
```
Expected: two projects generated, each with a `.cruft.json` (this is what
enables `cruft update` later).

- [ ] **Step 2: Full check matrix on both projects**

```bash
for p in my-project my-cli-app; do
  cd "$OUT/e2e/$p"
  git init -q && git add -A
  uv sync
  uv run pytest
  uv build
  uv run pre-commit run --all-files
  ! grep -rn --exclude-dir=.git --exclude-dir=.venv -e '{{' -e '{%' .
  cd -
done
```
Expected: everything passes in both projects; no Jinja residue.

- [ ] **Step 3: Check the CLI variant end-to-end**

```bash
cd "$OUT/e2e/my-cli-app"
uv run my-cli-app --version
uv run python -m my_cli_app --version
```
Expected: both print `0.1.0`.

- [ ] **Step 4: Confirm no Poetry reference survives**

```bash
cd /home/kriska/Projects/template-python
! grep -rin poetry --exclude-dir=.git --exclude-dir=docs .
```
Expected: no match (docs/ excluded: the spec legitimately mentions Poetry).

- [ ] **Step 5: Fix any fallout, then commit**

If any check failed, fix the corresponding template file (never the
generated copy), re-run the failing check, and commit the fix with a
`fix:` message. When everything is green:

```bash
git add -A
git commit -m "chore: validate template end-to-end with cruft" --allow-empty
```

---

## Self-Review Notes

- Spec coverage: variables (T1), sources + hook + tests incl. `test_version.py` always / `test_cli.py` CLI-only (T2), uv pyproject + Commitizen + Ruff `ignore = []` + generated mise.toml (T3), pre-commit uv-lock/ruff/commitizen + gitignore (T4), community files + Apache-2.0 (T5), 4 workflows + issue templates (T6), root mise.toml with cruft + `mise run create` + template README (T7), validation matrix incl. both variants, cruft generation and Jinja-residue scan (T8). No gap found.
- Version pins (`uv_build` bound, pre-commit `rev`s, `setup-uv` major) are resolved at implementation time with explicit lookup commands (T3 step 1, T4 step 1).
- Type consistency: `main(argv: list[str] | None = None) -> int` defined in T2 matches `[project.scripts]` in T3 and the tests in T2.

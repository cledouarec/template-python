# Python project template

Cookiecutter/[Cruft](https://cruft.github.io/cruft/) template for Python
projects managed with [uv](https://docs.astral.sh/uv/).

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
| `python_version` | Minimum supported Python version (default: 3.11, the oldest one not end-of-life) |
| `python_latest_version` | Python version used for development and CI, tested along with every version since `python_version` (default: 3.15, the latest stable) |
| `cli` | `yes` to generate a console entry point |

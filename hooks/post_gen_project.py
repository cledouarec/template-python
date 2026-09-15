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

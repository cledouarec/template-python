# Copyright {% now 'utc', '%Y' %} {{ cookiecutter.author_name }}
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

# Copyright {% now 'utc', '%Y' %} {{ cookiecutter.author_name }}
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

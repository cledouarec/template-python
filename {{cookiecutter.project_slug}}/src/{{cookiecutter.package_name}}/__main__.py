# Copyright {% now 'utc', '%Y' %} {{ cookiecutter.author_name }}
"""Entry point for ``python -m {{ cookiecutter.package_name }}``."""

import sys

from {{ cookiecutter.package_name }}.cli import main

if __name__ == "__main__":
    sys.exit(main())

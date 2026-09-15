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

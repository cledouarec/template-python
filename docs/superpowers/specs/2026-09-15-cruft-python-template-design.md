# Template de projet Python avec Cruft et uv — Design

**Date :** 2026-09-15
**Statut :** validé en discussion, en attente de relecture du spec

## Objectif

Créer un template Cookiecutter, utilisable via Cruft, qui génère des projets
Python reprenant les conventions des projets existants
[platform-connectors](https://github.com/cledouarec/platform-connectors) et
[jira2confluence-gantt](https://github.com/cledouarec/jira2confluence-gantt),
en remplaçant Poetry par uv.

Cruft (par opposition à Cookiecutter seul) permet aux projets générés de se
resynchroniser avec le template quand celui-ci évolue (`cruft update`).

## Structure du repo template

```
template-python/
├── cookiecutter.json
├── mise.toml                     # outillage du template : python, uv, cruft
├── README.md                     # doc d'utilisation du template
├── docs/superpowers/specs/       # ce document
├── hooks/
│   └── post_gen_project.py      # nettoyage conditionnel post-génération
└── {{cookiecutter.project_slug}}/
    ├── pyproject.toml
    ├── mise.toml                 # python {{python_version}} + uv
    ├── .pre-commit-config.yaml
    ├── .gitignore
    ├── README.md
    ├── CHANGELOG.md
    ├── CONTRIBUTING.md
    ├── CODE_OF_CONDUCT.md
    ├── LICENSE                   # Apache-2.0, fixe
    ├── .github/
    │   ├── ISSUE_TEMPLATE/
    │   │   ├── bug_report.md
    │   │   ├── config.yml
    │   │   └── feature_request.md
    │   └── workflows/
    │       ├── lint.yaml
    │       ├── test.yaml
    │       ├── release.yaml
    │       └── publish.yaml
    ├── src/{{cookiecutter.package_name}}/
    │   ├── __init__.py           # docstring module + __version__
    │   ├── cli.py                # seulement si cli == "yes"
    │   └── __main__.py           # seulement si cli == "yes"
    └── tests/
        ├── __init__.py
        ├── test_version.py       # toujours : importe le package, vérifie __version__
        └── test_cli.py           # seulement si cli == "yes"
```

## Variables du template (`cookiecutter.json`)

| Variable | Défaut | Rôle |
|---|---|---|
| `project_name` | `My Project` | Nom lisible (README, docs) |
| `project_slug` | dérivé : minuscules, tirets | Nom du dépôt / du paquet PyPI |
| `package_name` | dérivé : minuscules, underscores | Nom du package importable sous `src/` |
| `project_description` | phrase courte | `description` du pyproject, README |
| `author_name` | `Christophe Le Douarec` | Métadonnées pyproject |
| `author_email` | `ledouarec@gmail.com` | Métadonnées pyproject |
| `github_username` | `cledouarec` | URLs du dépôt (pyproject, README, CONTRIBUTING) |
| `cli` | `no` (choix `no`/`yes`) | Génère `cli.py`, `__main__.py` et `[project.scripts]` |
| `python_version` | `3.14` (latest stable) | `requires-python`, `target-version` Ruff, versions CI |

Le hook `hooks/post_gen_project.py` supprime `cli.py`, `__main__.py` et
`tests/test_cli.py` quand `cli == "no"` (les blocs `[project.scripts]`
conditionnels sont gérés par Jinja dans `pyproject.toml`).

## Migration Poetry → uv

| Poetry (existant) | uv (template) |
|---|---|
| `[tool.poetry]` + contraintes `^x.y` | `[project]` PEP 621, contraintes `>=x.y` |
| `[tool.poetry.group.dev.dependencies]` | `[dependency-groups]` `dev` |
| Backend `poetry-core` | Backend **`uv_build`** (natif uv, layout `src/` par défaut) |
| `poetry.toml` (`virtualenvs.in-project`) | Rien : comportement par défaut d'uv (`.venv` local) |
| Hooks pre-commit `poetry-check/lock/install` | Hook `uv-lock` de `astral-sh/uv-pre-commit` |
| CI : `snok/install-poetry`, `poetry install`, `poetry run` | CI : `astral-sh/setup-uv`, `uv sync`, `uv run` |
| `poetry publish --build` | `uv build` puis `uv publish` |

## Outillage conservé des projets d'exemple

- **Ruff** : lint `select = ["ALL"]` avec `ignore = []` (liste vide dans le
  template ; chaque projet généré ajoute ses ignores selon ses besoins),
  `preview = true`, ligne 79, format avec `docstring-code-format`,
  convention docstrings Google, per-file-ignores `tests/*` (`INP001`, `S101`
  — indispensables pour les `assert` de pytest), `target-version` dérivé de
  `python_version` (py314 par défaut).
- **pytest** + `pytest-cov` + `coverage` (pas de `pytest-asyncio` par
  défaut : seuls les projets asynchrones l'ajouteront eux-mêmes).
- **Commitizen** : `cz_conventional_commits`, `version_files` pointant sur
  `src/{{package_name}}/__init__.py:__version__` et `pyproject.toml:^version`,
  style de prompt repris tel quel.
- **pre-commit** : `uv-lock` + `ruff` (lint `--fix` + format) + `commitizen`.
- **Python** : `requires-python = ">={{python_version}}"` — la dernière
  version stable par défaut (3.14 aujourd'hui). Le défaut du template sera
  mis à jour à chaque nouvelle version de Python ; les workflows CI utilisent
  la même variable dans leur matrice.
- **Pylint : supprimé** (doublon avec Ruff, décision validée).
- **Licence : Apache-2.0 fixe** avec classifier correspondant.

## Gestion de l'outillage avec mise

Deux fichiers `mise.toml`, un à chaque niveau :

- **Racine du template** : installe ce qu'il faut pour utiliser le template —
  `python` (latest), `uv` (latest) et `cruft` (via le backend pipx/uv de
  mise). Fournit une tâche `mise run create` qui lance
  `cruft create <repo-du-template>` pour générer un nouveau projet.
- **Projet généré** (`{{project_slug}}/mise.toml`) : épingle
  `python = "{{python_version}}"` et `uv = "latest"`, pour que tout clone du
  projet obtienne la bonne version de Python avec un simple `mise install`.

## CI GitHub Actions (reprise de jira2confluence-gantt, adaptée uv)

- `lint.yaml` : push/PR sur `main` — setup-uv, `uv sync`,
  `uv run pre-commit run --all-files`.
- `test.yaml` : push/PR sur `main` — matrice ubuntu/macos/windows,
  `uv sync`, `uv run pytest`.
- `release.yaml` : push sur `main` — bump automatique via
  `commitizen-tools/commitizen-action` + GitHub Release
  (inchangé, indépendant de Poetry ; nécessite `PERSONAL_ACCESS_TOKEN`).
- `publish.yaml` : sur tag — `uv build` + `uv publish` avec le secret
  `PYPI_API_TOKEN`. Toujours inclus : inoffensif si le secret est absent.

## Validation du template

Après écriture, générer un projet de test dans le scratchpad pour **chaque
variante** (`cli=yes` et `cli=no`) via `cruft create` (ou `cookiecutter`
en repli), puis dans le projet généré :

1. `uv sync` — la résolution et l'installation passent ;
2. `uv run pytest` — les tests d'exemple passent ;
3. `uv build` — le paquet (sdist + wheel) se construit ;
4. `uv run pre-commit run --all-files` — lint/format propres sur le code généré ;
5. vérifier qu'aucun résidu Jinja (`{{`, `{%`) ne subsiste dans les fichiers générés.

## Hors périmètre

- Choix de licence multiple (Apache-2.0 fixe).
- Documentation type mkdocs/sphinx.
- Trusted publishing PyPI (on garde le token, comme l'existant).

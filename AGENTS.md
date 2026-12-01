# AGENTS.md (bsa-verter, Python)

This repo is a Python CLI (“BSA-Verter”) for checks on **BSA (Business & Systems Analysis) projects only**. Other tracks/branches are out of scope.

## Run / verify (exact)
From repo root (`/work`):
- Install deps: `python3 -m pip install -r requirements.txt` (or `python3 -m pip install -e .`).
- CLI: `python3 -m bsa_verter <command> ...` or installed script `bsa-verter`.
- Commands (see `bsa_verter/cli.py`): `list`, `info <project>`, `run [project] --dir <path> [-v] [--no-style]`, `style [project] --dir <path>`. No args → interactive (`bsa_verter/core/interactive.py`).
- Quick sanity: `python3 -m py_compile bsa_verter/**/*.py bsa_verter/*.py` and `python3 -m bsa_verter list`.
- Docker: `docker build -t bsa-verter .`; run with mounted project dir, e.g. `docker run --rm -v "$PWD:/workproj" bsa-verter run bsa-requirements --dir /workproj`.

No separate lint/typecheck/unit-test framework is configured. Do not invent `pytest`/`ruff`/`mypy` commands unless added to repo config.

## Architecture
- `bsa_verter/cli.py`: argparse CLI wiring + banner + command dispatch.
- `bsa_verter/core/runner.py`: test execution, `TestContext`, BSA-only enforcement, final report.
- `bsa_verter/core/loader.py`: test module discovery/validation. Loads Python files exporting `MODULE` dict.
- `bsa_verter/core/style_check.py`: basic artifact/text style checks.
- `bsa_verter/projects/registry.py`: **BSA-only** catalog/categories; `list_projects`, `show_project_info`.
- `bsa_verter/projects/detector.py`: **BSA-only** detection heuristics.
- `bsa_verter/ui/ascii.py`: rich console/banner/report helpers.
- `bsa_verter/tests/template.py`: test module template; `bsa_verter/tests/bsa-requirements.py`: example built-in module.

## Test modules (high signal)
- Discovery order (`bsa_verter/core/loader.py`): `bsa_verter/tests`, `<cwd>/.bsa-verter/tests`, `~/.bsa-verter/tests`.
- Module contract: `MODULE` dict with `id`, `name`, `suites` (each test has `name`, `run(ctx)`, optional `timeout` ms). Optional `setup/teardown/styleChecks/language/version`.
- `TestContext` provides assertions, `exec(cmd, timeout=30)`, `read_file/file_exists/write_temp_file`, and cleanup of `.bsa-verter-tmp` in target project dir.
- Run one BSA project: `python3 -m bsa_verter run <bsa-projectId> --dir <path> [-v] [--no-style]`. Runner rejects missing/non-BSA IDs.

## BSA-only scope / gotchas
- Keep `registry.py` BSA-only; do not re-add other tracks.
- Keep detector/runner/README/CLI messaging BSA-only.
- Python package uses `rich`; avoid adding heavy deps without need. `requirements.txt`/`pyproject.toml` are source of truth.
- Docker image is `python:3.12-alpine`, installs package via `pip install .`; `Dockerfile` and `.dockerignore` must stay in sync with package files.
- This repo was migrated from Node to Python; stale Node artifacts/config should not be reintroduced.

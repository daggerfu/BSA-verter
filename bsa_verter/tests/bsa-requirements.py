"""Пример тестового модуля BSA-Verter для проекта BSA Requirements."""

from pathlib import Path


def _files(project_dir: str):
    root = Path(project_dir)
    return [p for p in root.rglob("*") if p.is_file() and ".bsa-verter-tmp" not in p.parts]


def check_not_empty(ctx):
    ctx.assert_true(len(_files(ctx.project_dir)) > 0, "Project directory has no files")


def check_has_artifact(ctx):
    allowed = {".md", ".txt", ".pdf", ".doc", ".docx", ".odt", ".rst"}
    found = [p for p in _files(ctx.project_dir) if p.suffix.lower() in allowed]
    ctx.assert_true(len(found) > 0, "No artifact files found (.md/.txt/.pdf/.doc/.docx/.odt/.rst)")


def check_has_readme_or_requirements(ctx):
    names = {p.name.lower() for p in _files(ctx.project_dir)}
    ok = any("readme" in n or "requirement" in n or "требован" in n for n in names)
    ctx.assert_true(ok, "Expected a README/requirements file (name contains readme/requirement)")


MODULE = {
    "id": "bsa-requirements",
    "name": "BSA Requirements (example checks)",
    "version": "1.0.0",
    "language": "text",
    "suites": [
        {
            "name": "Basic structure",
            "tests": [
                {"name": "Project directory is not empty", "run": check_not_empty},
                {"name": "Has at least one artifact file", "run": check_has_artifact},
                {"name": "Has README or requirements-named file", "run": check_has_readme_or_requirements},
            ],
        }
    ],
}

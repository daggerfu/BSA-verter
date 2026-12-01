"""Basic style checks for BSA artifacts."""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from ..projects.registry import CATEGORIES, get_project
from ..ui.ascii import console, show_style_report


def _get_files_recursive(directory: str, extensions: List[str]) -> List[Path]:
    root = Path(directory)
    exts = set(e.lower() for e in extensions)
    out = []
    if not root.exists():
        return out
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if any(part in {".git", "node_modules", ".bsa-verter-tmp", "build", "obj"} for part in p.parts):
            continue
        if p.suffix.lower() in exts or p.name in exts:
            out.append(p)
    return out


def _check_text(dir_path: str) -> List[Dict]:
    issues = []
    files = _get_files_recursive(dir_path, [".md", ".txt", ".rst"])
    for f in files:
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        rel = str(f.relative_to(dir_path)) if str(f).startswith(str(Path(dir_path))) else str(f)
        lines = text.splitlines()
        for i, line in enumerate(lines, 1):
            if line.rstrip() != line and line.strip():
                issues.append({"file": rel, "line": i, "message": "Trailing whitespace", "severity": "warning"})
            if "\t" in line:
                issues.append({"file": rel, "line": i, "message": "Tab character found (prefer spaces)", "severity": "warning"})
        if not text.strip():
            issues.append({"file": rel, "line": 1, "message": "Empty file", "severity": "warning"})
    return issues


STYLE_CHECKERS = {
    "text": {"name": "BSA Artifact Style", "check": _check_text},
    "markdown": {"name": "Markdown/Text Style", "check": _check_text},
}


def run_style_check(project_id: str | None = None, options: Dict | None = None) -> List[Dict]:
    options = options or {}
    dir_path = options.get("dir", ".")
    language = None
    if project_id:
        project = get_project(project_id)
        if project:
            language = project.language
            cat = CATEGORIES.get(project.category)
            if cat:
                console.print(f"  {cat.icon} [bold {cat.color}]Style Check:[/] {project.name}")
    if not language:
        from ..projects.detector import detect_language
        language = detect_language(dir_path)
    if not language:
        console.print("[yellow]  ⚠️  Could not detect language/type for style checking.\n[/yellow]")
        return []
    checker = STYLE_CHECKERS.get(language)
    if not checker:
        console.print(f"[yellow]  ⚠️  No built-in style checker for {language}.\n[/yellow]")
        return []
    console.print(f"[dim]  Using: {checker['name']}[/dim]")
    console.print("[dim]  " + "─" * 40 + "\n[/dim]")
    try:
        issues = checker["check"](dir_path)
    except Exception as e:
        console.print(f"[red]  Style check failed: {e}[/red]")
        return []
    show_style_report(issues)
    return issues

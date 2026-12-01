"""Test module discovery/validation for Python test modules."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from typing import Any, Dict, List, Optional


def get_module_paths() -> List[Path]:
    base_dir = Path(__file__).resolve().parents[1]
    home = Path(os.environ.get("HOME", str(Path.home())))
    return [
        base_dir / "tests",                 # Built-in tests
        Path.cwd() / ".bsa-verter" / "tests",  # Project-local
        home / ".bsa-verter" / "tests",     # User-global
    ]


def _load_module_from_path(path: Path):
    spec = importlib.util.spec_from_file_location(f"bsa_test_{path.stem}_{abs(hash(str(path)))}", path)
    if not spec or not spec.loader:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, "MODULE", getattr(mod, "module", None))


def load_test_module(project_id: str) -> Optional[Dict[str, Any]]:
    for base in get_module_paths():
        if not base.exists():
            continue
        direct = base / f"{project_id}.py"
        if direct.exists():
            mod = _load_module_from_path(direct)
            if mod:
                return mod
        idx = base / project_id / "index.py"
        if idx.exists():
            mod = _load_module_from_path(idx)
            if mod:
                return mod
        try:
            for child in base.iterdir():
                if child.is_dir():
                    cand = child / f"{project_id}.py"
                    if cand.exists():
                        mod = _load_module_from_path(cand)
                        if mod:
                            return mod
        except Exception:
            pass
    return None


def list_available_modules() -> List[Dict[str, Any]]:
    modules = []
    for base in get_module_paths():
        if not base.exists():
            continue
        for path in base.rglob("*.py"):
            if path.name.startswith("_"):
                continue
            try:
                mod = _load_module_from_path(path)
                if mod and mod.get("id"):
                    modules.append({
                        "id": mod.get("id"),
                        "name": mod.get("name"),
                        "version": mod.get("version"),
                        "path": str(path),
                        "source": str(base),
                    })
            except Exception:
                pass
    return modules


def validate_module(module: Dict[str, Any]) -> Dict[str, Any]:
    errors = []
    if not module.get("id"):
        errors.append('Missing "id" field')
    if not module.get("name"):
        errors.append('Missing "name" field')
    suites = module.get("suites")
    if not isinstance(suites, list):
        errors.append('Missing or invalid "suites" array')
    else:
        for suite in suites:
            if not suite.get("name"):
                errors.append('Suite missing "name"')
            tests = suite.get("tests")
            if not isinstance(tests, list):
                errors.append(f'Suite "{suite.get("name", "?")}" missing "tests" array')
            else:
                for test in tests:
                    if not test.get("name"):
                        errors.append(f'Test in "{suite.get("name", "?")}" missing "name"')
                    if not callable(test.get("run")):
                        errors.append(f'Test "{test.get("name", "?")}" in "{suite.get("name", "?")}" missing "run" function')
    return {"valid": len(errors) == 0, "errors": errors}

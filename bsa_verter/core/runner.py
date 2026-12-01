"""Test runner for BSA Python test modules."""
from __future__ import annotations

import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..projects.registry import CATEGORIES, get_project
from ..ui.ascii import console, show_error, show_final_report, show_test_result
from .loader import load_test_module, validate_module
from .style_check import run_style_check


class TestError(Exception):
    pass


class TestContext:
    def __init__(self, project_dir: str, options: Optional[Dict] = None):
        self.project_dir = str(Path(project_dir).resolve())
        self.verbose = bool((options or {}).get("verbose", False))
        self.temp_files: List[str] = []

    def _path(self, path: str) -> Path:
        return Path(self.project_dir) / path

    def assert_true(self, condition: bool, message: str = "Assertion failed") -> None:
        if not condition:
            raise TestError(message)

    # JS-like aliases
    def assert_(self, condition: bool, message: str = "Assertion failed") -> None:
        self.assert_true(condition, message)

    assertEqual = lambda self, actual, expected, message=None: self.assert_equal(actual, expected, message)
    assertMatch = lambda self, value, pattern, message=None: self.assert_match(value, pattern, message)
    assertTruthy = lambda self, value, message=None: self.assert_true(bool(value), message or f"Expected truthy value, got {value!r}")
    assertFileExists = lambda self, path, message=None: self.assert_file_exists(path, message)

    def assert_equal(self, actual: Any, expected: Any, message: Optional[str] = None) -> None:
        if actual != expected:
            raise TestError(message or f"Expected {expected!r}, got {actual!r}")

    def assert_match(self, value: str, pattern: str, message: Optional[str] = None) -> None:
        if not re.search(pattern, value):
            raise TestError(message or f'Expected "{value}" to match /{pattern}/')

    def assert_file_exists(self, path: str, message: Optional[str] = None) -> None:
        if not self._path(path).exists():
            raise TestError(message or f"File not found: {path}")

    def exec(self, command: str, timeout: int = 30, **kwargs) -> Dict[str, Any]:
        try:
            cp = subprocess.run(
                command, shell=True, cwd=self.project_dir, text=True,
                capture_output=True, timeout=timeout, **kwargs
            )
            return {"stdout": cp.stdout, "stderr": cp.stderr, "exitCode": cp.returncode}
        except subprocess.TimeoutExpired as e:
            return {"stdout": e.stdout or "", "stderr": (e.stderr or "") + f"\nTimeout after {timeout}s", "exitCode": 124}
        except Exception as e:
            return {"stdout": "", "stderr": str(e), "exitCode": 1}

    def read_file(self, path: str) -> str:
        return self._path(path).read_text(encoding="utf-8", errors="ignore")

    def file_exists(self, path: str) -> bool:
        return self._path(path).exists()

    def write_temp_file(self, name: str, content: str) -> str:
        tmp_dir = self._path(".bsa-verter-tmp")
        tmp_dir.mkdir(parents=True, exist_ok=True)
        p = tmp_dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        self.temp_files.append(str(p))
        return str(p)

    def cleanup(self) -> None:
        shutil.rmtree(self._path(".bsa-verter-tmp"), ignore_errors=True)


def _run_single_test(test: Dict[str, Any], ctx: TestContext) -> Dict[str, Any]:
    timeout = int(test.get("timeout", 10000)) / 1000.0
    start = time.time()
    try:
        # Simple timeout via subprocess is only for ctx.exec; for python test run we rely on cooperative behavior.
        # Most BSA tests are quick; enforce wall-time check by running directly.
        test["run"](ctx)
        # No hard kill for arbitrary Python function; timeout is informational for now.
        duration = int((time.time() - start) * 1000)
        if duration > timeout * 1000:
            return {"name": test["name"], "passed": False, "duration": duration, "error": f"Timeout after {int(timeout*1000)}ms"}
        return {"name": test["name"], "passed": True, "duration": duration, "error": None}
    except Exception as e:
        return {"name": test["name"], "passed": False, "duration": int((time.time() - start) * 1000), "error": str(e)}


def run_tests(project_id: str, options: Optional[Dict] = None) -> None:
    options = options or {}
    project = get_project(project_id)
    if not project:
        show_error(f'Project "{project_id}" not found in BSA registry.')
        console.print("[dim]  This fork supports only BSA (business/system analysis) projects.\n[/dim]")
        console.print('[dim]  Run "bsa-verter list" to see available BSA projects.\n[/dim]')
        return
    if project.category != "BSA":
        show_error(f'Project "{project_id}" is not a BSA project.')
        console.print("[dim]  This fork supports only BSA (business/system analysis) projects.\n[/dim]")
        return

    cat = CATEGORIES[project.category]
    console.print(f"  {cat.icon} [bold {cat.color}]{project.name}[/]")
    console.print(f"[dim]  {project.description}[/dim]")
    console.print("[dim]  " + "─" * 50 + "\n[/dim]")

    with console.status("[cyan]Loading test module...[/cyan]", spinner="dots"):
        module = load_test_module(project_id)
    if not module:
        console.print("[red]  No test module found for this project.[/red]\n")
        console.print("[yellow]  📦 To create a test module, add a file:[/yellow]")
        console.print(f"[dim]     ~/.bsa-verter/tests/{project_id}.py[/dim]")
        console.print(f"[dim]     or .bsa-verter/tests/{project_id}.py in your project\n[/dim]")
        console.print("[cyan]  💡 Template:[/cyan]")
        console.print(f"[dim]{get_module_template(project_id, project)}[/dim]")
        return

    validation = validate_module(module)
    if not validation["valid"]:
        console.print("[red]Invalid test module:[/red]")
        for err in validation["errors"]:
            console.print(f"[red]    ✗ {err}[/red]")
        return

    console.print(f"[green]  Loaded: {module.get('name')} v{module.get('version','1.0.0')}[/green]\n")
    project_dir = options.get("dir", ".")
    ctx = TestContext(project_dir, options)
    all_results = []

    if callable(module.get("setup")):
        with console.status("[cyan]Running setup...[/cyan]", spinner="dots"):
            try:
                module["setup"](project_dir)
                console.print("[green]  Setup complete[/green]")
            except Exception as e:
                console.print(f"[red]  Setup failed: {e}[/red]")
                return

    for suite in module.get("suites", []):
        console.print(f"\n  [bold white]📋 {suite['name']}[/bold white]")
        console.print("[dim]  " + "─" * 40 + "[/dim]")
        suite_results = {"name": suite["name"], "passed": 0, "failed": 0, "total": len(suite.get("tests", [])), "duration": 0, "tests": []}
        for test in suite.get("tests", []):
            with console.status(f"[dim]{test['name']}[/dim]", spinner="dots"):
                result = _run_single_test(test, ctx)
            suite_results["duration"] += result["duration"]
            suite_results["tests"].append(result)
            if result["passed"]:
                suite_results["passed"] += 1
                console.print(f"    [green]✓[/green] [white]{test['name']}[/white] [dim]({result['duration']}ms)[/dim]")
            else:
                suite_results["failed"] += 1
                console.print(f"    [red]✗[/red] [white]{test['name']}[/white] [dim]({result['duration']}ms)[/dim]")
                if result["error"]:
                    console.print(f"[red]      → {result['error']}[/red]")
        all_results.append(suite_results)
        show_test_result(suite_results["name"], suite_results["passed"], suite_results["total"], suite_results["duration"])

    if options.get("style", True) and module.get("styleChecks"):
        console.print(f"\n  [bold white]🎨 Style Checks[/bold white]")
        console.print("[dim]  " + "─" * 40 + "[/dim]")
        for check in module.get("styleChecks", []):
            with console.status(f"[dim]{check.get('name','style')}[/dim]", spinner="dots"):
                try:
                    issues = check["check"](project_dir)
                except Exception as e:
                    console.print(f"[red]    ✗ {check.get('name')}: {e}[/red]")
                    continue
            if not issues:
                console.print(f"    [green]✓[/green] [white]{check.get('name')}[/white]")
            else:
                console.print(f"    [yellow]⚠[/yellow] [white]{check.get('name')}[/white] [yellow]({len(issues)} issues)[/yellow]")

    if callable(module.get("teardown")):
        try:
            module["teardown"](project_dir)
        except Exception:
            pass
    ctx.cleanup()
    show_final_report([{"name": s["name"], "passed": s["passed"], "total": s["total"], "duration": s["duration"]} for s in all_results])


def get_module_template(project_id: str, project: Any) -> str:
    return f'''
MODULE = {{
    "id": "{project_id}",
    "name": "{project.name} Tests",
    "version": "1.0.0",
    "language": "{project.language}",
    "setup": lambda project_dir: None,
    "suites": [
        {{
            "name": "Structure",
            "tests": [
                {{
                    "name": "Project directory exists",
                    "run": lambda ctx: ctx.assert_true(True),
                }}
            ],
        }}
    ],
}}
'''

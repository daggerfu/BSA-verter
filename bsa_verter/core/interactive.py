"""Interactive CLI flow using rich.prompt."""
from __future__ import annotations

from rich.prompt import Confirm, Prompt
from ..projects.registry import CATEGORIES, PROJECTS, get_projects_by_category, list_projects
from ..projects.detector import detect_project
from ..ui.ascii import console
from .runner import run_tests
from .style_check import run_style_check


def run_interactive(options: dict | None = None) -> None:
    options = options or {}
    console.print("  [cyan]What do you want to do?[/cyan]")
    console.print("  [green]1[/green] Run Tests")
    console.print("  [yellow]2[/yellow] Style Check Only")
    console.print("  [blue]3[/blue] List Projects")
    console.print("  [magenta]4[/magenta] Auto-detect Project")
    console.print("  [red]5[/red] Exit")
    choice = Prompt.ask("  Select", choices=["1", "2", "3", "4", "5"], default="1")
    if choice == "1":
        _select_and_run_tests(options)
    elif choice == "2":
        _select_and_run_style(options)
    elif choice == "3":
        list_projects("BSA")
    elif choice == "4":
        _interactive_detect(options)
    else:
        console.print("[dim]\n  Bye!\n[/dim]")


def _select_project():
    projects = get_projects_by_category("BSA")
    console.print("\n  [cyan]Select BSA project:[/cyan]")
    for i, p in enumerate(projects, 1):
        console.print(f"  [green]{i}[/green] [white]{p.name}[/white] [dim]- {p.description}[/dim]")
    idx = Prompt.ask("  Project number", default="1")
    try:
        i = int(idx) - 1
        if 0 <= i < len(projects):
            return projects[i]
    except Exception:
        pass
    console.print("[yellow]  Invalid selection.[/yellow]")
    return None


def _select_and_run_tests(options: dict) -> None:
    project = _select_project()
    if not project:
        return
    directory = Prompt.ask("  Project directory", default=".")
    verbose = Confirm.ask("  Verbose output?", default=False)
    console.print("")
    run_tests(project.id, {**options, "dir": directory, "verbose": verbose})


def _select_and_run_style(options: dict) -> None:
    project = _select_project()
    if not project:
        return
    directory = Prompt.ask("  Project directory", default=".")
    console.print("")
    run_style_check(project.id, {**options, "dir": directory})


def _interactive_detect(options: dict) -> None:
    directory = Prompt.ask("  Directory to scan", default=".")
    console.print("")
    detected = detect_project(directory)
    if detected:
        console.print(f"[green]  🔍 Detected: [bold]{detected.name}[/bold][/green]")
        console.print(f"[dim]     {detected.description}\n[/dim]")
        if Confirm.ask("  Run tests for this project?", default=True):
            run_tests(detected.id, {**options, "dir": directory})
    else:
        console.print("[yellow]  🤷 Could not auto-detect BSA project.[/yellow]")
        console.print('[dim]  Try selecting manually with "bsa-verter run <bsa-project-id>"\n[/dim]')

"""UI helpers using rich."""
from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()

BANNER = r"""
██████╗ ███████╗ █████╗     ██╗   ██╗███████╗██████╗ ████████╗███████╗██████╗ 
██╔══██╗██╔════╝██╔══██╗    ██║   ██║██╔════╝██╔══██╗╚══██╔══╝██╔════╝██╔══██╗
██████╔╝███████╗███████║    ██║   ██║█████╗  ██████╔╝   ██║   █████╗  ██████╔╝
██╔══██╗╚════██║██╔══██║    ╚██╗ ██╔╝██╔══╝  ██╔══██╗   ██║   ██╔══╝  ██╔══██╗
██████╔╝███████║██║  ██║     ╚████╔╝ ███████╗██║  ██║   ██║   ███████╗██║  ██║
╚═════╝ ╚══════╝╚═╝  ╚═╝      ╚═══╝  ╚══════╝╚═╝  ╚═╝   ╚═╝   ╚══════╝╚═╝  ╚═╝
"""


def show_banner() -> None:
    console.print(Text(BANNER, style="bold magenta"))
    console.print("  " + "─" * 57, style="dim")
    console.print("  [bold white]v1.0.0[/] [dim]│[/] [cyan]Автотестер проектов BSA (Business & Systems Analysis)[/] [dim]│[/] [yellow]by Hanzo Dev[/]")
    console.print("  " + "─" * 57 + "\n", style="dim")


def show_error(message: str) -> None:
    console.print(Panel(message, border_style="red", title="Error"))


def show_info(message: str) -> None:
    console.print(Panel(message, border_style="magenta", title="Info"))


def render_progress_bar(percent: int, width: int = 30) -> str:
    filled = round((percent / 100) * width)
    empty = width - filled
    if percent >= 90:
        color = "green"
    elif percent >= 70:
        color = "yellow"
    elif percent >= 50:
        color = "orange3"
    else:
        color = "red"
    return f"[dim][[/][{color}]{'█'*filled}[/][dim]{'░'*empty}[/][dim]][/] [{color}]{percent}%[/]"


def show_test_result(name: str, passed: int, total: int, duration_ms: int) -> None:
    pct = round((passed / total) * 100) if total else 0
    bar = render_progress_bar(pct, 30)
    status = "[bold green]✅ PASS[/]" if passed == total else "[bold red]❌ FAIL[/]"
    console.print(f"  {status} [bold white]{name}[/] {bar} [cyan]{passed}[/]/[white]{total}[/] [dim]({duration_ms}ms)[/]")


def show_final_report(results: list[dict]) -> None:
    total_tests = sum(r["total"] for r in results)
    total_passed = sum(r["passed"] for r in results)
    total_failed = total_tests - total_passed
    total_duration = sum(r["duration"] for r in results)
    pct = round((total_passed / total_tests) * 100) if total_tests else 0

    console.print("\n  " + "═" * 51, style="dim")
    console.print("  [bold white]📊 FINAL REPORT[/]")
    console.print("  " + "═" * 51 + "\n", style="dim")
    console.print(f"  [cyan]Total Tests:[/]    [bold white]{total_tests}[/]")
    console.print(f"  [green]Passed:[/]         [bold green]{total_passed}[/]")
    console.print(f"  [red]Failed:[/]         [bold red]{total_failed}[/]")
    console.print(f"  [yellow]Duration:[/]       [white]{total_duration}ms[/]")
    console.print(f"  [magenta]Success Rate:[/]   {render_progress_bar(pct)}\n")

    if total_tests and total_passed == total_tests:
        console.print("[bold green]  🎉 All tests passed![/]\n")
    else:
        console.print("[bold red]  💀 Fix issues before submitting.[/]\n")


def show_style_report(issues: list[dict]) -> None:
    if not issues:
        console.print("[bold green]  ✨ Style check passed![/]\n")
        return
    console.print(f"[bold red]  ⚠️  Found {len(issues)} style issue(s):[/]\n")
    for issue in issues:
        sev = "[bold red]ERROR[/]" if issue.get("severity") == "error" else "[bold yellow]WARN[/]"
        console.print(f"  {sev} [dim]{issue.get('file')}:{issue.get('line')}[/] {issue.get('message')}")
    console.print("")

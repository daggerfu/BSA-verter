"""CLI entry for BSA Verter (Python)."""
from __future__ import annotations

import argparse
import sys

from .core.interactive import run_interactive
from .core.runner import run_tests
from .core.style_check import run_style_check
from .projects.detector import detect_project
from .projects.registry import list_projects, show_project_info
from .ui.ascii import show_banner, console


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bsa-verter", description="BSA Verter — автотестер только для BSA-проектов")
    sub = parser.add_subparsers(dest="command")

    p_run = sub.add_parser("run", help="Run tests for a BSA project")
    p_run.add_argument("project", nargs="?", help="BSA project id")
    p_run.add_argument("-d", "--dir", default=".", help="Project directory")
    p_run.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    p_run.add_argument("--no-style", action="store_true", help="Skip style checks")

    p_style = sub.add_parser("style", help="Run only style checks")
    p_style.add_argument("project", nargs="?", help="BSA project id")
    p_style.add_argument("-d", "--dir", default=".", help="Project directory")

    sub.add_parser("list", help="List available BSA projects")

    p_info = sub.add_parser("info", help="Show info about a BSA project")
    p_info.add_argument("project", help="BSA project id")

    return parser


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.command:
        show_banner()
        run_interactive({})
        return 0

    if args.command == "run":
        show_banner()
        project = args.project
        if not project:
            detected = detect_project(args.dir)
            if detected:
                console.print(f"[cyan]  🔍 Auto-detected project: [bold]{detected.name}[/bold]\n[/cyan]")
                project = detected.id
        if not project:
            run_interactive({"dir": args.dir, "verbose": args.verbose, "style": not args.no_style})
        else:
            run_tests(project, {"dir": args.dir, "verbose": args.verbose, "style": not args.no_style})
        return 0

    if args.command == "style":
        show_banner()
        run_style_check(args.project, {"dir": args.dir})
        return 0

    if args.command == "list":
        show_banner()
        list_projects("BSA")
        return 0

    if args.command == "info":
        show_banner()
        show_project_info(args.project)
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

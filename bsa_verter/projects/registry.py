"""BSA-only project registry."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Category:
    name: str
    color: str
    icon: str


@dataclass(frozen=True)
class Project:
    id: str
    name: str
    category: str
    language: str
    description: str


CATEGORIES: Dict[str, Category] = {
    "BSA": Category(name="Business & Systems Analysis", color="#fdcb6e", icon="📋"),
}

PROJECTS: List[Project] = [
    Project("bsa-decomposition", "BSA00_Decomposition", "BSA", "text", "Decomposition"),
    Project("bsa-stakeholders", "BSA1_Stakeholders", "BSA", "text", "Stakeholder analysis"),
    Project("bsa-requirements", "BSA2_Requirements", "BSA", "text", "Requirements"),
    Project("bsa-how-to-req", "BSA3_HowToRequirements", "BSA", "text", "How to Requirements"),
    Project("bsa-domains", "BSA4_Domains", "BSA", "text", "Domains"),
    Project("bsa-diagrams", "BSA5_Diagrams", "BSA", "text", "Diagrams"),
    Project("bsa-bpmn", "BSA6_BPMN", "BSA", "text", "BPMN modeling"),
    Project("bsa-userstory", "BSA7_UserStory", "BSA", "text", "User stories"),
    Project("bsa-usecase", "BSA8_UseCase", "BSA", "text", "Use cases"),
    Project("bsa-objects-roles", "BSA9_Objects_and_Roles", "BSA", "text", "Objects and Roles"),
    Project("bsa-fx-design", "BSA10_FX_Design", "BSA", "text", "FX Design"),
    Project("bsa-user-interfaces", "BSA11_UserInterfaces", "BSA", "text", "User Interfaces"),
    Project("bsa-nfrs", "BSA12_NFRs", "BSA", "text", "Non-functional requirements"),
    Project("bsa-backlog-mgmt", "BSA13_BacklogMgmt", "BSA", "text", "Backlog management"),
    Project("bsa-system-integration", "BSA14_SystemIntegration", "BSA", "text", "System integration"),
    Project("bsa-rest", "BSA15_REST", "BSA", "text", "REST APIs"),
    Project("bsa-soap", "BSA16_SOAP", "BSA", "text", "SOAP APIs"),
]


def get_project(project_id: str) -> Optional[Project]:
    return next((p for p in PROJECTS if p.id == project_id), None)


def get_projects_by_category(category: str) -> List[Project]:
    cat = category.upper()
    return [p for p in PROJECTS if p.category == cat]


def search_projects(query: str) -> List[Project]:
    q = query.lower()
    return [p for p in PROJECTS if q in p.id.lower() or q in p.name.lower() or q in p.description.lower()]


def list_projects(category_filter: Optional[str] = None) -> None:
    from rich.console import Console
    from rich.table import Table

    console = Console()
    categories = {category_filter.upper(): CATEGORIES[category_filter.upper()]} if category_filter else CATEGORIES
    for cat_id, cat in categories.items():
        projects = [p for p in PROJECTS if p.category == cat_id]
        if not projects:
            continue
        console.print(f"\n  {cat.icon} [bold {cat.color}]{cat.name}[/] ({len(projects)} projects)")
        console.print("  " + "─" * 50)
        table = Table(show_header=True, header_style="cyan", box=None, padding=(0, 1))
        table.add_column("ID", style="dim")
        table.add_column("Name", style="white")
        table.add_column("Lang", style="yellow")
        table.add_column("Status")
        for p in projects:
            table.push = None
            table.add_row(p.id, p.name, p.language, "[dim]📦 No tests[/dim]")
        console.print(table)


def show_project_info(project_id: str) -> None:
    from rich.console import Console

    console = Console()
    project = get_project(project_id)
    if not project:
        console.print(f'[red]  ❌ Project "{project_id}" not found.[/red]')
        console.print('[dim]  Use "bsa-verter list" to see available BSA projects.[/dim]')
        return
    cat = CATEGORIES[project.category]
    console.print(f"  {cat.icon} [bold {cat.color}]{project.name}[/]")
    console.print("  " + "─" * 40)
    console.print(f"  [cyan]ID:[/]          {project.id}")
    console.print(f"  [cyan]Category:[/]    {cat.name}")
    console.print(f"  [cyan]Language:[/]    {project.language}")
    console.print(f"  [cyan]Description:[/] {project.description}")
    console.print(f"  [cyan]Tests:[/]       [dim]Not yet configured[/dim]")
    console.print(f"  [cyan]Style Rules:[/] {get_style_rules_for_language(project.language)}")
    console.print("")


def get_style_rules_for_language(lang: str) -> str:
    rules = {
        "text": "BSA artifact checks (naming/structure/content heuristics)",
        "markdown": "Markdown/document checks",
    }
    return rules.get(lang, "N/A")

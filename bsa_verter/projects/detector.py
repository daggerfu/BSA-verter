"""BSA-only project detection heuristics."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from .registry import PROJECTS, Project


def detect_project(directory: str = ".") -> Optional[Project]:
    try:
        path = Path(directory).resolve()
        files = [p.name for p in path.iterdir()] if path.exists() else []
        lower_files = [f.lower() for f in files]
        dir_name = path.name.lower()
        bsa_projects = [p for p in PROJECTS if p.category == "BSA"]

        for project in bsa_projects:
            if project.id.lower() in dir_name or project.name.lower() in dir_name:
                return project

        has_bsa_marker = any("bsa" in f for f in lower_files)
        if has_bsa_marker:
            for project in bsa_projects:
                token = project.name.lower().split("_")[-1]
                if token and any(token in f for f in lower_files):
                    return project
            hints = [
                ("stakeholder", "bsa-stakeholders"),
                ("requirement", "bsa-requirements"),
                ("domain", "bsa-domains"),
                ("diagram", "bsa-diagrams"),
                ("bpmn", "bsa-bpmn"),
                ("userstory", "bsa-userstory"),
                ("user_story", "bsa-userstory"),
                ("usecase", "bsa-usecase"),
                ("use_case", "bsa-usecase"),
                ("nfr", "bsa-nfrs"),
                ("rest", "bsa-rest"),
                ("soap", "bsa-soap"),
            ]
            for hint, pid in hints:
                if any(hint in f for f in lower_files):
                    return next((p for p in bsa_projects if p.id == pid), None)
        return None
    except Exception:
        return None


def detect_language(directory: str = ".") -> Optional[str]:
    try:
        path = Path(directory)
        ext_map = {"md": "text", "txt": "text", "pdf": "text", "doc": "text", "docx": "text", "drawio": "text"}
        counts = {}
        for p in path.iterdir():
            if p.is_file():
                lang = ext_map.get(p.suffix.lstrip(".").lower())
                if lang:
                    counts[lang] = counts.get(lang, 0) + 1
        if not counts:
            return None
        return sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[0][0]
    except Exception:
        return None

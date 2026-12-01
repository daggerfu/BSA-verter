"""BSA Verter - BSA-only project checker."""
from .core.runner import run_tests, TestContext, TestError
from .core.style_check import run_style_check, STYLE_CHECKERS
from .core.loader import load_test_module, validate_module, list_available_modules
from .projects.registry import PROJECTS, CATEGORIES, get_project, get_projects_by_category, search_projects
from .projects.detector import detect_project, detect_language

__all__ = [
    'run_tests', 'TestContext', 'TestError',
    'run_style_check', 'STYLE_CHECKERS',
    'load_test_module', 'validate_module', 'list_available_modules',
    'PROJECTS', 'CATEGORIES', 'get_project', 'get_projects_by_category', 'search_projects',
    'detect_project', 'detect_language',
]

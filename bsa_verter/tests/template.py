"""Шаблон тестового модуля BSA-Verter.

Скопируйте в ~/.bsa-verter/tests/<project-id>.py или .bsa-verter/tests/<project-id>.py
"""

MODULE = {
    "id": "bsa-requirements",
    "name": "BSA Requirements Tests",
    "version": "1.0.0",
    "language": "text",
    "setup": lambda project_dir: None,
    "suites": [
        {
            "name": "Structure",
            "tests": [
                {
                    "name": "README exists",
                    "run": lambda ctx: ctx.assert_file_exists("README.md", "README.md not found"),
                },
            ],
        }
    ],
    "styleChecks": [
        {
            "name": "BSA artifacts basic check",
            "check": lambda project_dir: [],
        }
    ],
    "teardown": lambda project_dir: None,
}

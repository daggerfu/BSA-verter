# BSA-Verter (Python)

**Кастомный автотестер только для проектов BSA (Business & Systems Analysis).**  
Форк переписан на Python. Другие ветки/треки этим инструментом **не проверяются**.

## Установка

```bash
# Из корня репозитория
python3 -m pip install -r requirements.txt
# или установка пакета (рекомендуется для CLI)
python3 -m pip install -e .
```

После установки пакета доступна команда `bsa-verter`. Без установки можно запускать:

```bash
python3 -m bsa_verter --help
```

## Использование

```bash
# Интерактивный режим
bsa-verter
# или
python3 -m bsa_verter

# Список BSA-проектов
bsa-verter list

# Информация о проекте
bsa-verter info bsa-requirements

# Запуск проверок по BSA-проекту
bsa-verter run bsa-requirements --dir /path/to/project
bsa-verter run bsa-bpmn --dir /path/to/project --no-style -v

# Только style-проверка
bsa-verter style bsa-requirements --dir /path/to/project
```


## Docker (Alpine)

```bash
# Сборка образа
docker build -t bsa-verter .

# Показать справку / список проектов
docker run --rm bsa-verter --help
docker run --rm bsa-verter list

# Запуск проверки проекта из хоста (монтируем каталог проекта)
docker run --rm -v "$PWD:/workproj" bsa-verter run bsa-requirements --dir /workproj
```
## BSA-only scope

- Поддерживается **только** категория BSA.
- Реестр проектов: `bsa_verter/projects/registry.py`.
- Детектор: `bsa_verter/projects/detector.py` (детектит только BSA).
- Раннер: `bsa_verter/core/runner.py` отклоняет не-BSA project ID.
- Примеры ID: `bsa-requirements`, `bsa-bpmn`, `bsa-userstory`, `bsa-rest`, `bsa-nfrs`.

## Архитектура

```
bsa-verter/
├── pyproject.toml
├── requirements.txt
├── README.md
├── AGENTS.md
├── Dockerfile
├── .dockerignore
└── bsa_verter/
    ├── __init__.py
    ├── __main__.py
    ├── cli.py                  # argparse CLI
    ├── core/
    │   ├── runner.py           # выполнение тестов, TestContext
    │   ├── loader.py           # поиск/валидация Python test modules
    │   ├── style_check.py      # базовые проверки артефактов
    │   └── interactive.py      # интерактивный режим
    ├── projects/
    │   ├── registry.py         # BSA-only каталог
    │   └── detector.py         # BSA-only детектор
    ├── ui/
    │   └── ascii.py            # rich UI
    └── tests/
        ├── template.py             # шаблон тестового модуля
        └── bsa-requirements.py     # пример готового тестового модуля
```

## Тестовые модули (Python)

Модули ищутся в порядке:
1. `bsa_verter/tests/` (встроенные)
2. `<cwd>/.bsa-verter/tests/` (локальные для проверяемого проекта/запуска)
3. `~/.bsa-verter/tests/` (глобальные пользовательские)

Формат модуля: Python файл, экспортирующий `MODULE` dict.

```python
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
                    "timeout": 10000,  # ms
                    "run": lambda ctx: ctx.assert_file_exists("README.md"),
                }
            ],
        }
    ],
    "styleChecks": [
        {"name": "Basic", "check": lambda project_dir: []}
    ],
    "teardown": lambda project_dir: None,
}
```

`TestContext` API: `assert_true/assert_equal/assert_match/assert_file_exists`, `exec`, `read_file`, `file_exists`, `write_temp_file`, `cleanup`. Temp dir: `.bsa-verter-tmp` внутри проверяемого проекта.

## Разработка

```bash
python3 -m py_compile bsa_verter/**/*.py bsa_verter/*.py
python3 -m bsa_verter list
python3 -m bsa_verter run bsa-requirements --dir /path/to/project --no-style
```

В репозитории нет отдельного lint/typecheck/unit-test фреймворка; не добавляйте вымышленные команды в документацию.

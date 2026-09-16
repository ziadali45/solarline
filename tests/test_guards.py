"""Repository guards: hygiene, layering, SQL shape and size limits."""

import ast
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "solarline"

FORBIDDEN_TRACKED = (
    "STATE.md",
    "TODO.md",
    "PLAN.md",
    "NOTES.md",
    "SCRATCH.md",
    ".env",
)


def tracked_files() -> list[str]:
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True)
    return out.stdout.splitlines()


def test_no_internal_notes_or_secrets_tracked() -> None:
    for name in tracked_files():
        assert pathlib.Path(name).name not in FORBIDDEN_TRACKED, name
        assert not name.endswith((".db", ".log", ".pyc")), name
        assert "__pycache__" not in name


def test_gitignore_covers_required_patterns() -> None:
    ignore = (ROOT / ".gitignore").read_text()
    for pattern in (
        ".env",
        "*.log",
        "__pycache__/",
        ".pytest_cache/",
        ".ruff_cache/",
        ".mypy_cache/",
        ".coverage",
        "htmlcov/",
        "dist/",
        "build/",
        "*.egg-info/",
        ".venv/",
        "node_modules/",
        ".DS_Store",
        "STATE.md",
        "TODO.md",
        "PLAN.md",
        "NOTES.md",
        "SCRATCH.md",
    ):
        assert pattern in ignore, pattern
    assert "!.env.example" in ignore


def test_no_module_over_500_lines() -> None:
    for path in SRC.glob("*.py"):
        lines = len(path.read_text().splitlines())
        assert lines <= 500, f"{path.name} has {lines} lines"


def test_no_assert_todo_print_or_local_imports_in_src() -> None:
    for path in SRC.glob("*.py"):
        tree = ast.parse(path.read_text())
        optional = {
            id(inner) for stmt in tree.body if isinstance(stmt, ast.Try) for inner in ast.walk(stmt)
        }
        for node in ast.walk(tree):
            assert not isinstance(node, ast.Assert), path.name
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                assert node.col_offset == 0 or id(node) in optional, f"local import in {path.name}"
        text = path.read_text()
        assert "TODO" not in text and "FIXME" not in text, path.name
        assert "print(" not in text or path.name == "cli.py", path.name


def test_domain_never_reads_environment() -> None:
    for path in SRC.glob("*.py"):
        # Boundary modules read the environment; domain code never does.
        if path.name in ("cli.py", "observability.py", "secrets.py"):
            continue
        assert "os.environ" not in path.read_text(), path.name


def test_sql_interpolation_sites_allowlisted() -> None:
    # diagnostics counts catalog tables (closed-shape names only)
    allowed = {
        "store.py",
        "reports.py",
        "engine.py",
        "diagnostics.py",
        "reports_common.py",
        "reports_diary.py",
        # reports_lookup holds the diary/search queries moved out of
        # reports.py; same closed-shape tables, bounded loops
        "reports_lookup.py",
        # checkspec builds checks from literal declaration specs only;
        # identifiers come from catalog declarations, operators validated
        "checkspec.py",
    }
    pattern = re.compile(r'f"[^"]*(SELECT|INSERT|UPDATE|DELETE|CREATE)')
    for path in SRC.glob("*.py"):
        if pattern.search(path.read_text()):
            assert path.name in allowed, path.name


def test_no_query_calls_inside_loops() -> None:
    # Bounded exceptions: migration DDL statements, one query per
    # entity in pipeline/search, one savepoint row per import
    # record, one batched ref query per target table in engine,
    # one count per declared backlog query / catalog entity in
    # diagnostics.
    allowed = {
        "schema.py",
        "reports.py",
        "transfer.py",
        "engine.py",
        "checks.py",
        "diagnostics.py",
        "reports_lookup.py",
    }
    query_names = {"query", "query_one", "fetch", "execute", "aggregate"}
    for path in SRC.glob("*.py"):
        if path.name in allowed:
            continue
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, (ast.For, ast.While)):
                for inner in ast.walk(node):
                    if isinstance(inner, ast.Call) and isinstance(inner.func, ast.Attribute):
                        assert inner.func.attr not in query_names, (
                            f"{path.name}:{inner.lineno} query in loop"
                        )


def test_env_vars_documented() -> None:
    documented = (ROOT / ".env.example").read_text()
    used: set[str] = set()
    for path in SRC.glob("*.py"):
        used |= set(re.findall(r"SOLARLINE_[A-Z_]+", path.read_text()))
    for name in used:
        assert name in documented, name


def test_version_single_source() -> None:
    init = (SRC / "__init__.py").read_text()
    version = re.search(r'__version__ = "([^"]+)"', init)
    assert version is not None
    pyproject = (ROOT / "pyproject.toml").read_text()
    assert f'version = "{version.group(1)}"' in pyproject
    changelog = (ROOT / "CHANGELOG.md").read_text()
    assert version.group(1) in changelog


def test_command_reference_matches_catalog() -> None:
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "command_reference", ROOT / "tools" / "command_reference.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    documented = (ROOT / "docs" / "command-reference.md").read_text()
    assert documented == module.render()


def test_service_parser_specs_match_calls() -> None:
    """Parser specs and dispatch calls declare the same commands.

    The two registries are keyed by command name; this pin makes a
    hand-sync slip (a command dispatched but not parsed, or a parser
    field the call never receives) a test failure, not a runtime one.
    """
    from solarline import cli_services

    calls = cli_services.SERVICE_CALLS
    specs = cli_services._PARSER_SPECS
    assert set(calls) <= set(specs)
    assert set(specs) - set(calls) == {"diagnose", "import-telemetry"}
    for command, (_help, positional, integers, defaults, optional) in specs.items():
        fields = calls.get(
            command, (None, positional + cli_services._EXTRA_FIELDS.get(command, ()))
        )[1]
        for group in (positional, integers, tuple(defaults), optional):
            assert set(group) <= set(fields), (command, group, fields)

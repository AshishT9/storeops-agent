"""Architecture rules, checked by reading the source."""

import ast
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
MAX_FUNCTION_LINES = 80
FILES = [p for p in SRC.rglob("*.py") if p.name != "__init__.py"]


def imports(path):
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom):
            yield node.module or ""
        elif isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)


def test_routers_do_not_reach_storage_or_the_model():
    for path in (SRC / "routers").glob("*.py"):
        for module in imports(path):
            assert not module.startswith(("src.repositories", "src.tools", "google", "sqlite3"))


def test_only_config_reads_the_environment():
    for path in FILES:
        if path.parent.name != "config":
            assert "os.environ" not in path.read_text() and "getenv" not in path.read_text(), path


def test_functions_stay_short():
    for path in FILES:
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                assert node.end_lineno - node.lineno < MAX_FUNCTION_LINES, (path, node.name)


def test_every_module_has_a_test_file():
    names = {p.name for p in Path(__file__).parent.rglob("test_*.py")}
    assert [p for p in FILES if f"test_{p.name}" not in names] == []

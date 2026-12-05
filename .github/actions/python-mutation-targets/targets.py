"""The mutmut names a pull request must leave without surviving mutants, split into shards.

Usage: targets.py <base ref> <shards> [<shard>]
The same rule as the web's mutation-targets.sh: every source module the pull request changes,
plus every source module a changed test imports (a deleted test counts through the imports it
had on the base branch). Sources are the paths in [tool.mutmut] source_paths. Each module
becomes one name glob per function mutmut mutates, dealt round-robin across the shards.
Without <shard> it writes `matrix`, the shards that got work, to $GITHUB_OUTPUT; with it,
`names`, that shard's globs.
"""

import ast
import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path

ROOTS = ("src/", "source/")
# mutmut leaves any other decorated function alone: decorators run at definition time.
KEPT_DECORATORS = {"staticmethod", "classmethod"}
NO_MUTATE = "pragma: no mutate"
MIN_PER_SHARD = 3


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def module_of(path: str) -> str:
    for root in ROOTS:
        path = path.removeprefix(root)
    return path.removesuffix(".py").removesuffix("/__init__").replace("/", ".")


def is_source(path: str, sources: list[str]) -> bool:
    return path.endswith(".py") and any(
        path == s.rstrip("/") or path.startswith(s.rstrip("/") + "/") for s in sources
    )


def source_file(module: str, sources: list[str]) -> str | None:
    stem = module.replace(".", "/")
    for root in ("", *ROOTS):
        for candidate in (f"{root}{stem}.py", f"{root}{stem}/__init__.py"):
            if Path(candidate).is_file() and is_source(candidate, sources):
                return candidate
    return None


def imported(text: str) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            names.add(node.module)
            names.update(f"{node.module}.{alias.name}" for alias in node.names)
    return names


def is_test(path: str) -> bool:
    name = Path(path).name
    return path.startswith("tests/") and name.startswith("test_") and name.endswith(".py")


def changed_sources(base: str, sources: list[str]) -> set[str]:
    changed = git("diff", "--name-only", "--find-renames", "--diff-filter=AMD", f"{base}...HEAD")
    files: set[str] = set()
    for path in changed.splitlines():
        if is_test(path):
            text = Path(path).read_text() if Path(path).is_file() else git("show", f"{base}:{path}")
            files.update(f for m in imported(text) if (f := source_file(m, sources)))
        elif is_source(path, sources) and Path(path).is_file():
            files.add(path)
    return files


def _is_ellipsis(statement: ast.stmt) -> bool:
    return isinstance(statement, ast.Expr) and getattr(statement.value, "value", None) is ...


def mutated(node: ast.FunctionDef | ast.AsyncFunctionDef, lines: list[str]) -> bool:
    decorators = {d.id if isinstance(d, ast.Name) else "" for d in node.decorator_list}
    if not decorators <= KEPT_DECORATORS or len(node.decorator_list) > 1:
        return False
    body = node.body[1:] if ast.get_docstring(node) is not None else node.body
    if all(isinstance(s, ast.Pass) or _is_ellipsis(s) for s in body):
        return False
    code = [lines[n - 1] for s in body for n in range(s.lineno, (s.end_lineno or s.lineno) + 1)]
    return not all(NO_MUTATE in line for line in code if line.strip())


def function_globs(path: str) -> list[str]:
    module, text = module_of(path), Path(path).read_text()
    lines = text.splitlines()
    globs = []
    for node in ast.parse(text).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and mutated(node, lines):
            globs.append(f"{module}.x_{node.name}__mutmut_*")
        elif isinstance(node, ast.ClassDef):
            globs.extend(
                f"{module}.xǁ{node.name}ǁ{item.name}__mutmut_*"
                for item in node.body
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and mutated(item, lines)
            )
    return globs


def main(base: str, shards: int, shard: int | None) -> None:
    sources = tomllib.loads(Path("pyproject.toml").read_text())["tool"]["mutmut"]["source_paths"]
    globs = [g for f in sorted(changed_sources(base, sources)) for g in function_globs(f)]
    # Some functions yield no mutant (`return a, b`), and mutmut fails when a shard's globs all
    # match nothing: at least MIN_PER_SHARD functions a shard makes that all but impossible.
    used = max(1, min(shards, len(globs) // MIN_PER_SHARD))
    dealt = [globs[i::used] for i in range(used)]
    if shard is None:
        output = f"matrix={json.dumps([i for i, part in enumerate(dealt) if part])}"
        print(f"{len(globs)} functions to mutate across {shards} shards")
    else:
        names = dealt[shard] if shard < used else []
        output = f"names={' '.join(names)}"
        print("\n".join(names) or "nothing to mutate")
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        out.write(output + "\n")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else None)

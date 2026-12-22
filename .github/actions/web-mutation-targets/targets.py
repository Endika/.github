"""The source files a pull request must leave without surviving mutants, comma-separated.

Usage: targets.py <base ref>, with one regular expression per line in $INCLUDE and $EXCLUDE.
Every changed source file counts. A changed or deleted test counts through the source it is
named after or, when no source has its name, through every source it imports.
"""

import os
import posixpath
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

TEST = re.compile(r"^tests/(.*)\.test\.[jt]sx?$")
CODE = re.compile(r"(?<!\.d)(?<!\.test)\.(?:[jt]sx?|mjs)$")
IMPORT = re.compile(r"""(?:\bfrom|\bimport)\s*\(?\s*['"]([^'"]+)['"]""")
EXTENSIONS = (".ts", ".tsx", ".js", ".mjs")
SUFFIXES = ("", ".ts", ".tsx", "/index.ts")

Rule = Callable[[str], bool]


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def rule(include: str, exclude: str) -> Rule:
    wanted, unwanted = (
        [re.compile(line.strip()) for line in lines.splitlines() if line.strip()]
        for lines in (include, exclude)
    )
    return lambda path: (
        CODE.search(path) is not None
        and any(p.search(path) for p in wanted)
        and not any(p.search(path) for p in unwanted)
    )


def imported(test: str, text: str) -> set[str]:
    found = set()
    for spec in IMPORT.findall(text):
        if spec.startswith("@/"):
            path = f"src/{spec[2:]}"
        elif spec.startswith("."):
            path = posixpath.normpath(posixpath.join(posixpath.dirname(test), spec))
        else:
            continue
        found.update([f for s in SUFFIXES if Path(f := path + s).is_file()][:1])
    return found


def named_after(test: str, imports: set[str]) -> set[str]:
    """tests/a/Event.restore.test.ts belongs to src/a/Event.ts when there is no Event.restore.ts.

    A test under tests/scripts belongs to a file under scripts.
    """
    stem = TEST.sub(r"\1", test)
    while True:
        mirror = {
            f
            for root in ("src/", "")
            for s in EXTENSIONS
            if Path(f := f"{root}{stem}{s}").is_file()
        }
        name = posixpath.basename(stem)
        own = mirror or {f for f in imports if CODE.sub("", posixpath.basename(f)) == name}
        if own or "." not in name:
            return own
        stem = stem.rpartition(".")[0]


def sources_of(test: str, text: str) -> set[str]:
    imports = imported(test, text)
    return named_after(test, imports) or imports


def targets(base: str, counts: Rule) -> list[str]:
    # A file moved untouched is the same code or the same test; moved and edited, it is a new one.
    changed = git("diff", "--name-only", "--find-renames=100%", "--diff-filter=AMD", f"{base}...HEAD")
    files: set[str] = set()
    for path in changed.splitlines():
        if TEST.match(path):
            text = Path(path).read_text() if Path(path).is_file() else git("show", f"{base}:{path}")
            files |= sources_of(path, text)
        elif Path(path).is_file():
            files.add(path)
    return sorted(f for f in files if counts(f))


if __name__ == "__main__":
    if not os.environ["INCLUDE"].strip():
        sys.exit("mutation-include is empty: nothing would ever be mutated")
    print(",".join(targets(sys.argv[1], rule(os.environ["INCLUDE"], os.environ["EXCLUDE"]))))

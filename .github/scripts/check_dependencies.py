#!/usr/bin/env python3
"""Compare upstream module files and Go imports, ignoring code-only changes."""
import re
import subprocess
import sys


def dependency_inputs(commit):
    paths = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", "-z", commit]
    ).split(b"\0")
    modules = {}
    imports = set()
    for raw_path in paths:
        path = raw_path.decode("utf-8")
        if not path.endswith(".go") and path not in {"go.mod", "go.sum"}:
            continue
        data = subprocess.check_output(["git", "show", f"{commit}:{path}"])
        if path in {"go.mod", "go.sum"}:
            modules[path] = data
            continue
        # Mask comments while retaining quoted strings, so commented imports
        # and comments between an import keyword and its declaration are ignored.
        source = data.decode("utf-8")
        source = re.sub(
            r'"(?:\\.|[^"\\])*"|`[^`]*`|//[^\n]*|/\*.*?\*/',
            lambda match: " " if match[0].startswith(("//", "/*")) else match[0],
            source,
            flags=re.S,
        )
        for match in re.finditer(
            r'^\s*import\s+(\([^)]*\)|(?:[\w.]+\s+)?(?:"[^"\n]*"|`[^`]*`))',
            source,
            flags=re.M,
        ):
            imports.update(re.findall(r'"([^"\n]*)"|`([^`]*)`', match[1]))
    return modules, imports


if __name__ == "__main__":
    print("changed" if dependency_inputs(sys.argv[1]) != dependency_inputs(sys.argv[2]) else "unchanged")

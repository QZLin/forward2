#!/usr/bin/env python3
"""Rename the lowercase plugin name in all tracked UTF-8 text files."""
import argparse
from pathlib import Path
import re
import subprocess

# Include names such as forward_requests_total and /forward, but keep
# forward2, forwarder and Go identifiers such as Forward unchanged.
NAME = re.compile(r"(?<![A-Za-z0-9])forward(?![A-Za-z0-9])")


def rename(check=False):
    paths = subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")
    found = False
    for raw_path in paths:
        if not raw_path:
            continue
        path = Path(raw_path.decode("utf-8"))
        # Module paths and checksum entries belong to Go, not text replacement.
        if path.name in {"go.mod", "go.sum"}:
            continue
        if path.is_symlink() or not path.is_file():
            continue
        data = path.read_bytes()
        if b"\0" in data:
            continue
        try:
            content = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        renamed = NAME.sub("forward2", content)
        if renamed != content:
            found = True
            print(path)
            if not check:
                path.write_bytes(renamed.encode("utf-8"))
    return found


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        found = rename(args.check)
    except (OSError, UnicodeError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"Rename failed: {error}\n")
    raise SystemExit(1 if args.check and found else 0)

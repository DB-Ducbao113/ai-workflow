#!/usr/bin/env python3
"""Convert supported documents under a directory to Markdown without changing sources."""

import argparse
from pathlib import Path

SUPPORTED = {".pdf", ".docx", ".pptx", ".xlsx", ".xls", ".html", ".htm", ".csv", ".json", ".xml", ".epub", ".ipynb"}
EXCLUDED = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Directory containing documents")
    parser.add_argument("output", type=Path, help="Separate output directory for .md files")
    args = parser.parse_args()
    source = args.source.expanduser().resolve()
    requested_output = args.output.expanduser().absolute()
    if requested_output.is_symlink():
        parser.error("output must not contain symlinks")
    output = requested_output.resolve()
    if not source.is_dir():
        parser.error("source must be an existing directory")
    if output == source or source in output.parents:
        parser.error("output must be outside the source directory")

    try:
        from markitdown import MarkItDown
    except ImportError:
        parser.error("Install the pinned dependency from tooling/document-conversion/requirements.txt")
    converter = MarkItDown()
    passed = failed = 0
    for path in sorted(source.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED:
            continue
        if any(part in EXCLUDED for part in path.relative_to(source).parts):
            continue
        if any(part.is_symlink() for part in (path, *path.parents)):
            print(f"SKIP (symlink): {path}")
            continue
        target = output / path.relative_to(source).with_suffix(".md")
        if target.exists() or target.is_symlink():
            print(f"SKIP (exists): {target}")
            continue
        try:
            if any(part.is_symlink() for part in target.parents):
                raise ValueError("output directory must not contain symlinks")
            result = converter.convert_local(str(path))
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("x", encoding="utf-8") as stream:
                stream.write(result.markdown or "")
            print(f"PASS: {path} -> {target}")
            passed += 1
        except Exception as exc:
            print(f"FAIL: {path}: {exc}")
            failed += 1
    print(f"Converted: {passed}; failed: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Generate or verify the artifact's deterministic SHA-256 manifest."""

from __future__ import annotations

import argparse
import hashlib
import hmac
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "SHA256SUMS"
SKIP_PARTS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "reproduced"}
SKIP_NAMES = {"SHA256SUMS", ".DS_Store"}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def included(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    return (
        path.is_file()
        and not path.is_symlink()
        and path.name not in SKIP_NAMES
        and path.suffix != ".pyc"
        and not any(part in SKIP_PARTS for part in relative.parts)
    )


def artifact_files() -> list[Path]:
    return sorted((path for path in ROOT.rglob("*") if included(path)), key=lambda p: p.relative_to(ROOT).as_posix())


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def generate() -> int:
    files = artifact_files()
    lines = [f"{digest(path)}  {path.relative_to(ROOT).as_posix()}\n" for path in files]
    MANIFEST.write_text("".join(lines), encoding="utf-8")
    print(f"wrote {MANIFEST.name} with {len(files)} entries")
    return 0


def read_manifest() -> dict[str, str]:
    if not MANIFEST.is_file():
        raise ValueError(f"missing manifest: {MANIFEST}")
    expected: dict[str, str] = {}
    for line_number, raw_line in enumerate(MANIFEST.read_text(encoding="utf-8").splitlines(), 1):
        checksum, separator, relative = raw_line.partition("  ")
        if not separator or not SHA256_RE.fullmatch(checksum):
            raise ValueError(f"{MANIFEST.name}:{line_number}: malformed entry")
        candidate = Path(relative)
        if candidate.is_absolute() or ".." in candidate.parts or not relative:
            raise ValueError(f"{MANIFEST.name}:{line_number}: unsafe path {relative!r}")
        if relative in expected:
            raise ValueError(f"{MANIFEST.name}:{line_number}: duplicate path {relative!r}")
        expected[relative] = checksum
    return expected


def verify() -> int:
    expected = read_manifest()
    actual_paths = {path.relative_to(ROOT).as_posix(): path for path in artifact_files()}
    missing = sorted(set(expected) - set(actual_paths))
    extra = sorted(set(actual_paths) - set(expected))
    mismatched = [
        relative
        for relative in sorted(set(expected) & set(actual_paths))
        if not hmac.compare_digest(expected[relative], digest(actual_paths[relative]))
    ]
    if missing or extra or mismatched:
        for label, paths in (("missing", missing), ("unlisted", extra), ("mismatch", mismatched)):
            for relative in paths:
                print(f"{label}: {relative}", file=sys.stderr)
        return 1
    print(f"SHA-256 manifest verified: {len(expected)} files")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("generate", "verify"))
    args = parser.parse_args()
    return generate() if args.command == "generate" else verify()


if __name__ == "__main__":
    raise SystemExit(main())

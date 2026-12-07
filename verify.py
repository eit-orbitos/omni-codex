"""Verify the complete delivered SHA-256 manifest (integrity, not authorship)."""

from pathlib import Path, PurePosixPath
import hashlib
import re


ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "SHA256SUMS.txt"
IGNORED_DIRECTORIES = {".git", "__pycache__", ".pytest_cache", ".venv", "venv", "output"}


def is_delivered_file(path):
    relative = path.relative_to(ROOT)
    return (
        path.is_file()
        and relative.as_posix() != "SHA256SUMS.txt"
        and not any(part in IGNORED_DIRECTORIES for part in relative.parts)
        and path.suffix not in {".pyc", ".pyo"}
    )


def main():
    listed = set()
    for number, line in enumerate(MANIFEST.read_text(encoding="utf-8").splitlines(), 1):
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if match is None:
            raise SystemExit(f"FAIL: malformed manifest line {number}")
        digest, name = match.groups()
        relative = PurePosixPath(name)
        if relative.is_absolute() or ".." in relative.parts or "\\" in name or name in listed:
            raise SystemExit(f"FAIL: invalid or duplicate manifest path at line {number}")
        path = ROOT.joinpath(*relative.parts)
        if not path.resolve().is_relative_to(ROOT) or path.is_symlink() or not path.is_file():
            raise SystemExit(f"FAIL: missing or unsafe file: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"FAIL: SHA-256 mismatch: {name}")
        listed.add(name)
    actual = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if is_delivered_file(p)}
    if actual != listed:
        raise SystemExit(f"FAIL: manifest coverage mismatch; unlisted={sorted(actual-listed)}; missing={sorted(listed-actual)}")
    print(f"PASS: {len(listed)} file hashes and complete manifest coverage.")


if __name__ == "__main__":
    main()

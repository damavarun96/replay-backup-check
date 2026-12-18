"""Read-only verification of video backups with the same relative paths."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

SUFFIXES = {".mp4", ".mkv", ".mov", ".webm", ".m4v", ".avi", ".ts"}

def inventory(root):
    def fail(exc):
        raise exc
    files = {}
    for directory, dirs, names in os.walk(root, onerror=fail, followlinks=False):
        parent = Path(directory)
        dirs[:] = [d for d in dirs if not (parent / d).is_symlink()]
        for name in names:
            item = parent / name
            if item.suffix.lower() in SUFFIXES and not item.is_symlink() and item.is_file():
                files[item.relative_to(root).as_posix()] = item
    return files

def fingerprint(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            sha.update(chunk)
        after = os.fstat(stream.fileno())
    key = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)
    if key(before) != key(after) or key(after) != key(path.stat()):
        raise OSError("file changed during verification")
    return sha.digest()

def inspect(source, backup):
    result = []
    src, dst = inventory(source), inventory(backup)
    if not src:
        raise ValueError("source contains no supported video files")
    for path in sorted(src.keys() | dst.keys()):
        if path not in dst:
            status = "missing"
        elif path not in src:
            status = "extra"
        else:
            a, b = src[path], dst[path]
            if not a.stat().st_size or not b.stat().st_size:
                status = "empty"
            elif a.stat().st_size != b.stat().st_size:
                status = "size_mismatch"
            elif fingerprint(a) != fingerprint(b):
                status = "checksum_mismatch"
            else:
                status = "verified"
        result.append({"path": path, "status": status})
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("backup", type=Path)
    p.add_argument("--json", action="store_true", help="write a JSON report to stdout")
    args = p.parse_args()
    try:
        a, b = (q.resolve(strict=True) for q in (args.source, args.backup))
        if not a.is_dir() or not b.is_dir() or a == b or a in b.parents or b in a.parents:
            raise ValueError("choose two separate, non-overlapping directories")
        rows = inspect(a, b)
    except (OSError, ValueError) as exc:
        print(f"Cannot verify: {exc}", file=sys.stderr)
        return 2
    counts = {s: sum(row["status"] == s for row in rows)
              for s in sorted({row["status"] for row in rows})}
    if args.json:
        print(json.dumps({"counts": counts, "files": rows}, indent=2))
    else:
        for row in rows:
            print(f'{row["status"]:18} {row["path"]}')
        print(", ".join(f"{s}: {n}" for s, n in counts.items()))
    return int(any(row["status"] not in {"verified", "extra"} for row in rows))

if __name__ == "__main__":
    sys.exit(main())

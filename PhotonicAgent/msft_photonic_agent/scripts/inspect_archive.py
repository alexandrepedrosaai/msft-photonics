import argparse
import json
from pathlib import Path, PurePosixPath
import stat
from zipfile import ZipFile


def directory_totals(archive):
    totals, seen = {}, set()
    with ZipFile(archive) as package:
        for entry in package.infolist():
            parts = entry.filename.rstrip('/').split('/')
            if any(part in ('', '.', '..') for part in parts) or '\\' in entry.filename or ':' in parts[0]:
                raise ValueError(f"Unexpected archive path: {entry.filename}")
            if entry.filename in seen or stat.S_ISLNK(entry.external_attr >> 16):
                raise ValueError(f"Duplicate or symbolic-link member: {entry.filename}")
            seen.add(entry.filename)
            path = PurePosixPath(*parts)
            for parent in path.parents:
                if parent != PurePosixPath('.'):
                    totals.setdefault(str(parent), 0)
            if entry.is_dir():
                totals.setdefault(str(path), 0)
            elif len(parts) < 2:
                raise ValueError("Archive members must be inside a project folder")
            else:
                totals[str(path.parent)] += entry.file_size
        bad = package.testzip()
        if bad is not None:
            raise ValueError(f"CRC failed for {bad}")
    if not totals:
        raise ValueError("Archive has no project directories")
    return dict(sorted(totals.items()))


def main():
    parser = argparse.ArgumentParser(description="Check ZIP integrity and per-directory direct bytes")
    parser.add_argument("archive", type=Path)
    parser.add_argument("--minimum", type=int, default=12288)
    args = parser.parse_args()
    if args.minimum < 0:
        parser.error("minimum cannot be negative")
    totals = directory_totals(args.archive)
    failed = [key for key, size in totals.items() if size < args.minimum]
    print(json.dumps({"minimum_direct_bytes": args.minimum, "direct_bytes": totals, "below_minimum": failed}, indent=2))
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())

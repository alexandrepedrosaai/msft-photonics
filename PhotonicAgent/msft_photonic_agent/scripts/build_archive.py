import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

from inspect_archive import directory_totals

EXCLUDED_PARTS = {'.git', '.venv', 'venv', '__pycache__', '.pytest_cache', '.mypy_cache', 'build', 'dist'}
EXCLUDED_SUFFIXES = {'.pyc', '.pyo', '.zip', '.o', '.obj', '.exe', '.so', '.dll'}


def select_paths(root, tracked):
    if tracked:
        data = subprocess.check_output(['git','ls-files','-z','--cached'],cwd=root)
        names = [Path(os.fsdecode(part)) for part in data.split(bytes([0])) if part]
    else:
        names = [p.relative_to(root) for p in root.rglob('*') if p.is_file() or p.is_symlink()]
    for relative in sorted(set(names)):
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError(f'Invalid relative path: {relative}')
        if EXCLUDED_PARTS.intersection(relative.parts) or relative.suffix.lower() in EXCLUDED_SUFFIXES:
            continue
        if relative.name in {'report.json', 'latency', 'link-budget'}:
            continue
        path = root/relative
        chain = [root.joinpath(*relative.parts[:k]) for k in range(1,len(relative.parts)+1)]
        if any(part.is_symlink() for part in chain) or not path.is_file():
            raise ValueError(f'Expected a regular non-symlink file: {relative}')
        yield relative, path


def build(root, output, tracked, minimum):
    if minimum < 0:
        raise ValueError('Minimum must not be negative')
    root, output = root.resolve(), output.resolve()
    if not root.is_dir() or not (root/'pmm.py').is_file():
        raise ValueError('Expected a project root containing pmm.py')
    if output.suffix.lower() != '.zip' or output.is_relative_to(root) or output.exists():
        raise ValueError('Choose a new .zip path outside the project tree')
    if not output.parent.is_dir():
        raise ValueError('Output parent must already exist')
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        archive_path = Path(scratch)/'candidate.zip'
        count = 0
        with ZipFile(archive_path,'w',ZIP_DEFLATED,compresslevel=9) as archive:
            for relative, source in select_paths(root,tracked):
                entry = ZipInfo('msft-photonic-agent/'+relative.as_posix(), (1980,1,1,0,0,0))
                entry.create_system = 3
                entry.external_attr = (0o100755 if relative.suffix=='.sh' else 0o100644) << 16
                archive.writestr(entry,source.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
                count += 1
        totals = directory_totals(archive_path)
        insufficient = {path:size for path,size in totals.items() if size < minimum}
        if insufficient:
            raise ValueError(f'Direct-directory minimum not met: {insufficient}')
        # Exclusive creation works on filesystems without hard-link support.
        with archive_path.open('rb') as source:
            destination = output.open('xb')
            try:
                with destination:
                    shutil.copyfileobj(source, destination)
            except BaseException:
                output.unlink(missing_ok=True)
                raise
    digest = hashlib.sha256()
    with output.open('rb') as stream:
        for chunk in iter(lambda: stream.read(65536), b''):
            digest.update(chunk)
    return {'files':count, 'zip_bytes':output.stat().st_size, 'sha256':digest.hexdigest(),
            'minimum_direct_bytes':minimum, 'direct_bytes':totals}


def main():
    parser = argparse.ArgumentParser(description='Build a deterministic local project ZIP')
    parser.add_argument('root',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--tracked',action='store_true')
    parser.add_argument('--minimum',type=int,default=12288)
    args = parser.parse_args()
    try:
        result = build(args.root,args.output,args.tracked,args.minimum)
    except (ValueError,OSError,subprocess.CalledProcessError) as error:
        parser.exit(2,f'Build failed: {error}\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()

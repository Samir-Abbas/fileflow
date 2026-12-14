import argparse
import json
import re
from datetime import datetime, timezone
from uuid import uuid4
import os
import stat
from pathlib import Path

VERSION = '0.3.0'
CATEGORIES = {
    'Images': {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg'},
    'Documents': {'.pdf', '.docx', '.txt', '.md', '.pptx'},
    'Spreadsheets': {'.csv', '.xlsx', '.xls'},
    'Videos': {'.mp4', '.mov', '.mkv', '.avi'},
    'Audio': {'.mp3', '.wav', '.flac', '.m4a'},
    'Archives': {'.zip', '.rar', '.7z', '.gz'},
    'Code': {'.py', '.js', '.html', '.css', '.json', '.ps1'},
    'Installers': {'.exe', '.msi'},
}


def load_rules(path):
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(data, dict):
        raise ValueError('Rules must be an object mapping categories to extensions')
    rules = {}
    seen = set()
    for name, extensions in data.items():
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 _-]{0,63}', name) or name.endswith(' ') or name.upper() in {'CON','PRN','AUX','NUL', *[f'COM{i}' for i in range(1,10)], *[f'LPT{i}' for i in range(1,10)]}:
            raise ValueError(f'Unsafe category: {name}')
        if not isinstance(extensions, list):
            raise ValueError('Extensions must be a list')
        for ext in extensions:
            if not isinstance(ext, str) or not re.fullmatch(r'\.[A-Za-z0-9]+', ext):
                raise ValueError('Extensions must look like .pdf')
            ext = ext.lower()
            if ext in seen:
                raise ValueError(f'Duplicate extension: {ext}')
            seen.add(ext)
            rules[ext] = name
    return rules


def categorise(path, rules=None):
    if rules and path.suffix.lower() in rules:
        return rules[path.suffix.lower()]
    for category, extensions in CATEGORIES.items():
        if path.suffix.lower() in extensions:
            return category
    return 'Other'


def occupied(path):
    return os.path.lexists(path)


def available_destination(path):
    candidate = path
    index = 1
    while occupied(candidate):
        candidate = path.with_name(f'{path.stem}_{index}{path.suffix}')
        index += 1
    return candidate


def is_link_or_reparse(path):
    info = path.lstat()
    return path.is_symlink() or bool(
        getattr(info, 'st_file_attributes', 0)
        & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0x400))


def build_plan(folder, rules=None, exclude=()):
    if not folder.is_dir() or is_link_or_reparse(folder):
        raise NotADirectoryError(str(folder))
    return [(path, available_destination(folder / categorise(path, rules) / path.name))
            for path in sorted(folder.iterdir(), key=lambda p: p.name.casefold())
            if path.resolve() not in exclude and not is_link_or_reparse(path) and path.is_file() and not path.name.startswith('.')]


def move_file(source, destination):
    if is_link_or_reparse(source) or not source.is_file():
        raise OSError('Source is not a regular file')
    parent = destination.parent
    parent.mkdir(exist_ok=True)
    if is_link_or_reparse(parent) or not parent.is_dir():
        raise OSError('Unsafe destination directory')
    # Hard links fail if the destination exists, without overwriting it.
    # Both paths are within the same folder tree; unsupported filesystems fail safely.
    candidate = available_destination(destination)
    while True:
        try:
            os.link(source, candidate)
            break
        except FileExistsError:
            candidate = available_destination(destination)
    try:
        source.unlink()
    except OSError:
        # Preserve both names if rollback itself fails.
        candidate.unlink()
        raise
    return candidate


def open_log(folder):
    directory = folder / '.fileflow-logs'
    directory.mkdir(exist_ok=True)
    if is_link_or_reparse(directory) or not directory.is_dir():
        raise OSError('Unsafe log directory')
    path = directory / f'{uuid4().hex}.jsonl'
    return path, path.open('x', encoding='utf-8')


def record(log, event, source, destination):
    log.write(json.dumps({'event': event, 'source': str(source.absolute()),
                          'destination': str(destination.absolute()),
                          'time': datetime.now(timezone.utc).isoformat()}) + '\n')
    log.flush()
    os.fsync(log.fileno())


def main():
    parser = argparse.ArgumentParser(description='Safely organise files by extension.')
    parser.add_argument('folder', type=Path, help='Folder to inspect')
    parser.add_argument('--version', action='version', version=VERSION)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true', help='Preview only (default)')
    mode.add_argument('--apply', action='store_true', help='Move files')
    parser.add_argument('--rules', type=Path, help='Custom JSON rules')
    args = parser.parse_args()
    try:
        rules = load_rules(args.rules) if args.rules else None
        plan = build_plan(args.folder, rules, {args.rules.resolve()} if args.rules else ())
        log_path, log = open_log(args.folder) if args.apply and plan else (None, None)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Error: {exc}\n')
    print(f'FILEFLOW v{VERSION}')
    print('APPLY - moving files' if args.apply else 'DRY RUN - no files will be moved')
    print('-' * 55)
    moved = failed = 0
    for source, destination in plan:
        try:
            if args.apply:
                record(log, "planned", source, destination)
                destination = move_file(source, destination)
                moved += 1
                try:
                    record(log, "moved", source, destination)
                except OSError as exc:
                    failed += 1
                    print(f"[ERROR] Move succeeded but logging failed: {exc}. Stopping.")
                    break
            print(f'{source.name} -> {destination.parent.name}/{destination.name}')
        except OSError as exc:
            failed += 1
            print(f'[ERROR] {source.name}: {exc}')
    if log:
        log.close()
        print(f"Log: {log_path}")
    if args.apply:
        print(f'\n{moved} moved, {failed} failed.')
    else:
        print(f'\n{len(plan)} files detected. No changes made.')
    return int(bool(failed))


if __name__ == '__main__':
    raise SystemExit(main())

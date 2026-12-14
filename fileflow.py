import argparse
from pathlib import Path

VERSION = '0.1.0'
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


def categorise(path):
    for category, extensions in CATEGORIES.items():
        if path.suffix.lower() in extensions:
            return category
    return 'Other'


def build_plan(folder):
    if not folder.is_dir():
        raise NotADirectoryError(str(folder))
    return [(path, folder / categorise(path) / path.name)
            for path in sorted(folder.iterdir(), key=lambda p: p.name.casefold())
            if not path.is_symlink() and path.is_file() and not path.name.startswith('.')]


def main():
    parser = argparse.ArgumentParser(description='Preview file organisation without modifying files.')
    parser.add_argument('folder', type=Path, help='Folder to inspect')
    parser.add_argument('--version', action='version', version=VERSION)
    parser.add_argument('--dry-run', action='store_true', help='Preview only (default in v0.1)')
    args = parser.parse_args()
    try:
        plan = build_plan(args.folder)
    except OSError as exc:
        parser.exit(1, f'Error: {exc}\n')
    print(f'FILEFLOW v{VERSION}\nDRY RUN - no files will be moved\n' + '-' * 55)
    for source, destination in plan:
        print(f'{source.name} -> {destination.parent.name}/{destination.name}')
    print(f'\n{len(plan)} files detected. No changes made.')


if __name__ == '__main__':
    main()

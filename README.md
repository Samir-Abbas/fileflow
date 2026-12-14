# FileFlow

A Python file organisation utility. Version 0.1 previews categorisation of files by extension without moving or modifying anything.

## Usage

Requires Python 3.10+; no external dependencies.

```powershell
py fileflow.py "C:\path\to\folder" --dry-run
py -m unittest -v
```

Only immediate files are inspected; subdirectories, symbolic links and dotfiles are skipped. Windows hidden attributes are not checked. Unknown extensions go to Other. File movement, conflict handling, custom rules and undo are planned for future versions.

## v0.2 — Apply changes

Preview: `py fileflow.py test_files --dry-run`

Move files: `py fileflow.py test_files --apply`

Existing files are not overwritten; conflicting names receive numeric suffixes.
Moves use hard links followed by removal of the original name, requiring a
filesystem supporting hard links (such as NTFS). Unsupported moves fail safely.
Use a disposable test folder until undo is implemented. No recursive scanning.

## Custom rules and logging (v0.3)

Custom rules override defaults for listed extensions; other defaults remain.

```powershell
py fileflow.py test_files --rules rules.example.json --dry-run
py fileflow.py test_files --rules rules.example.json --apply
```

Apply runs with files to move create a JSON Lines journal in the target's
`.fileflow-logs` directory. Planned and completed movements are recorded.
Logs contain absolute paths; keep them private. Dry runs create no logs.
Undo is not implemented yet. An interrupted move may lack a completion record.

## Undo (v0.4)

Select a session log created by v0.4 or later. Preview first:

```powershell
py fileflow.py test_files --undo test_files/.fileflow-logs/SESSION.jsonl
py fileflow.py test_files --undo test_files/.fileflow-logs/SESSION.jsonl --apply
```

Undo skips occupied original paths, missing files, changed fingerprints and older logs without fingerprints. Empty category directories remain. Interrupted operations require manual inspection; do not run concurrent sessions or modify files during execution. SHA-256 verification reads the entire file. Requires Python 3.11+ and a hard-link-capable filesystem.

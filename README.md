# FileFlow

A dependency-free Python CLI for organising files by extension, with preview-first operation, collision protection, custom rules and reversible sessions.

## Requirements

Python 3.11+ and a hard-link-capable filesystem (e.g. NTFS). Designed for Windows; the standard-library implementation also supports compatible POSIX filesystems.

## Quick start

```powershell
git clone https://github.com/samir-abbas/fileflow.git
cd fileflow
py fileflow.py --help
py fileflow.py "C:\path\to\folder"
py fileflow.py "C:\path\to\folder" --apply
```

Preview is the default. Test on disposable files first and keep backups. Only immediate files are inspected; directories, dotfiles, hidden Windows files and symbolic links/reparse points are skipped. Unknown extensions go to Other. Conflicting names receive numeric suffixes; existing files are not overwritten.

## Custom rules

```json
{"Photos": [".jpg", ".png"], "University": [".pdf", ".docx"]}
```

```powershell
py fileflow.py test_files --rules rules.example.json
py fileflow.py test_files --rules rules.example.json --apply
```

Custom rules override the defaults for listed extensions only.

## Undo

Apply sessions create JSONL logs in the target folder's `.fileflow-logs` directory. Select the desired session (v0.4 or later):

```powershell
$log = Get-ChildItem test_files\.fileflow-logs\*.jsonl | Sort-Object LastWriteTime -Descending | Select-Object -First 1
py fileflow.py test_files --undo "$($log.FullName)"
py fileflow.py test_files --undo "$($log.FullName)" --apply
```

Undo verifies SHA-256 fingerprints and metadata, skips missing or changed files and occupied original paths, and records successful reversals. Empty category folders remain. Logs contain private absolute paths; do not publish them.

## Limitations

Moves use hard links followed by removal of the original name. Unsupported filesystems fail safely. Hashing reads entire files and can be slow for large files. Interrupted operations or logging failures may require manual recovery. Do not run concurrent sessions, edit files during execution, or use untrusted logs. Older logs without fingerprints cannot be undone. Undo is not a substitute for backups.

## Tests

```powershell
py -m unittest -v
```

Tests use temporary directories. Released under the MIT License.

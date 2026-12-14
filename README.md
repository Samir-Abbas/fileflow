# FileFlow

A Python file organisation utility. Version 0.1 previews categorisation of files by extension without moving or modifying anything.

## Usage

Requires Python 3.10+; no external dependencies.

```powershell
py fileflow.py "C:\path\to\folder" --dry-run
py -m unittest -v
```

Only immediate files are inspected; subdirectories, symbolic links and dotfiles are skipped. Windows hidden attributes are not checked. Unknown extensions go to Other. File movement, conflict handling, custom rules and undo are planned for future versions.

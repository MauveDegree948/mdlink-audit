# mdlink-audit

A small offline checker for relative file links in Markdown. It reports missing targets with the source file and line number, without making network requests or changing files.

## Usage

Requires Python 3 and only the standard library. From this directory, run:

    python mdlink_audit.py path/to/notes

Pass files or directories; with no arguments it scans the current directory. Directories are searched recursively for .md and .markdown files.

Exit status is 0 when no issues are found and 1 for missing targets or read errors.

## Limitations

This is a lightweight pattern-based checker, not a full Markdown parser. It does not check anchors, web URLs, reference-style links  or every Markdown edge case.

## Tests

    python -m unittest -v
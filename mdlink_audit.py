"""Audit local Markdown links without network access."""
import argparse
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

LINK = re.compile(r'''!?\[[^\]\n]*\]\(\s*(?:<([^>\n]*)>|([^)\s]+))(?:\s+["'][^"']*["'])?\s*\)''')

def links(text):
	fence = None
	for number, line in enumerate(text.splitlines(), 1):
		marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
		if marker:
			token = marker.group(1)
			if fence is None: fence = token
			elif token[0] == fence[0] and len(token) >= len(fence): fence = None
			continue
		if fence is not None: continue
		line = re.sub(r"\x60[^\x60]*\x60", "", line)
		for match in LINK.finditer(line):
			yield number, match.group(1) or match.group(2)

def check_file(path):
	for number, raw in links(path.read_text(encoding="utf-8-sig")):
		if not raw or raw.startswith(("#", "/")) or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", raw): continue
		target = unquote(raw.split("#", 1)[0].split("?", 1)[0])
		if Path(target).anchor: continue
		if target and not (path.parent / target).exists():
			yield number, raw

def main():
	parser = argparse.ArgumentParser(description="Check local Markdown links without network access.")
	parser.add_argument("paths", nargs="*", default=["."], help="Markdown files or directories")
	args = parser.parse_args()
	files = set()
	errors = 0
	for name in args.paths:
		path = Path(name)
		if path.is_dir():
			files.update(p for p in path.rglob("*") if p.is_file() and p.suffix.lower() in (".md", ".markdown"))
		elif path.is_file(): files.add(path)
		else:
			print(f"{path}: not found", file=sys.stderr)
			errors += 1
	for path in sorted(files):
		try:
			for number, raw in check_file(path):
				print(f"{path}:{number}: missing {raw}")
				errors += 1
		except (OSError, UnicodeError, ValueError) as exc:
			print(f"{path}: {exc}", file=sys.stderr)
			errors += 1
	print(f"Checked {len(files)} file(s); {errors} issue(s).")
	return 1 if errors else 0

if __name__ == "__main__":
	sys.exit(main())
import tempfile
import unittest
from pathlib import Path
from mdlink_audit import links, check_file

class AuditTests(unittest.TestCase):
	def test_links_and_code(self):
		sample = "[one](a.md)\n\x60[skip](x)\x60\n~~~\n[x](skip)\n~~~\n![img](pic.png)"
		self.assertEqual(list(links(sample)), [(1, "a.md"), (6, "pic.png")])

	def test_files(self):
		with tempfile.TemporaryDirectory() as tmp:
			root = Path(tmp)
			(root / "with space.md").write_text("", encoding="utf-8")
			doc = root / "index.md"
			doc.write_text("[ok](with%20space.md#top)\n[bad](gone.md)\n[web](https://example.com)\n[self](#top)", encoding="utf-8")
			self.assertEqual(list(check_file(doc)), [(2, "gone.md")])

if __name__ == "__main__":
	unittest.main()
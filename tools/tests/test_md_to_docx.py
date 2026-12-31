"""md_to_docx.py: a Markdown file becomes a well-formed Word package (Word itself is not used)."""
import pathlib
import subprocess
import sys
import tempfile
import unittest
import xml.dom.minidom
import zipfile

TOOLS = pathlib.Path(__file__).resolve().parents[1]
SOURCE = """# Heading one

Some **bold** text with a [link](https://example.org) and `code`.

- first
- second

| Name | Count |
|---|---|
| a | 1 |

```
x = 1
```
"""


class MarkdownTest(unittest.TestCase):
    def test_builds_a_valid_document(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            (tmp / "in.md").write_text(SOURCE, encoding="utf-8")
            done = subprocess.run([sys.executable, "-B", str(TOOLS / "md_to_docx.py"), "out.docx", "A title", "in.md", "--no-word"],
                                  cwd=tmp, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(done.returncode, 0, done.stderr)
            with zipfile.ZipFile(tmp / "out.docx") as package:
                for name in package.namelist():
                    if name.endswith((".xml", ".rels")):
                        xml.dom.minidom.parseString(package.read(name))
                document = package.read("word/document.xml").decode("utf-8")
            for expected in ("A title", "Heading one", "<w:tbl>", "bold", "w:hyperlink", "x = 1"):
                self.assertIn(expected, document)


if __name__ == "__main__":
    unittest.main()

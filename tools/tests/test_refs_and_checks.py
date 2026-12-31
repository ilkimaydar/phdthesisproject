"""make_refs.py (from a cache, no network), number_gate.py and abstract_vs_tables.py (on the example paper)."""
import contextlib
import io
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOLS = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import make_refs  # noqa: E402

JOURNAL = {"source": "crossref", "type": "journal-article", "doi": "10.0000/x",
           "authors": [{"given": "Ada Mary", "family": "Byron"}, {"given": "Alan", "family": "Turing"}],
           "title": "A Study of Shadows", "container": "Journal of Examples", "short_container": "",
           "volume": "3", "issue": "2", "page": "10-19", "year": 2024, "month": 5}
ARXIV = {"source": "arxiv", "arxiv_id": "2001.00001", "authors": [{"given": "A.", "family": "B"}], "title": "Short title", "year": 2020, "month": 1}


class ReferenceTest(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(make_refs.classify("https://doi.org/10.1109/ABC.2018.1"), ("doi", "10.1109/abc.2018.1"))
        self.assertEqual(make_refs.classify("arXiv:1707.08945v5"), ("arxiv", "1707.08945"))
        self.assertIsNone(make_refs.classify("not an id"))

    def test_formats(self):
        line = make_refs.format_reference(JOURNAL, {"study", "shadows"})
        self.assertEqual(line, 'A. M. Byron and A. Turing, "A study of shadows," *J. of Examples*, vol. 3, no. 2, '
                               "pp. 10\u201319, May 2024, doi: 10.0000/x.")
        self.assertEqual(make_refs.format_reference(ARXIV), 'A. B, "Short title," arXiv:2001.00001, 2020.')

    def test_offline_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = pathlib.Path(tmp) / "cache.jsonl"
            cache.write_text(json.dumps(dict(ARXIV, id="arxiv:2001.00001")) + "\n", encoding="utf-8")
            out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
            with contextlib.redirect_stdout(out):
                code = make_refs.main(["2001.00001", "2002.00002", "--cache", str(cache), "--offline"])
                out.flush()
            text = out.buffer.getvalue().decode("utf-8")
            self.assertEqual(code, 1)
            self.assertIn('"Short title,"', text)
            self.assertIn("NO RECORD", text)


class CheckTest(unittest.TestCase):
    def run_tool(self, tool, folder):
        return subprocess.run([sys.executable, "-B", str(TOOLS / tool), str(folder)], capture_output=True, text=True, encoding="utf-8")

    def test_example_passes_and_a_stray_number_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp) / "paper"
            shutil.copytree(TOOLS / "examples" / "paper", folder)
            for tool in ("number_gate.py", "abstract_vs_tables.py"):
                done = self.run_tool(tool, folder)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            text = (folder / "paper.md").read_text(encoding="utf-8")
            (folder / "paper.md").write_text(text.replace("raises 6 false alarms", "raises 7 false alarms"), encoding="utf-8")
            gate = self.run_tool("number_gate.py", folder)
            self.assertEqual(gate.returncode, 1)
            self.assertIn("MISSING 7", gate.stdout)
            self.assertEqual(self.run_tool("abstract_vs_tables.py", folder).returncode, 1)


if __name__ == "__main__":
    unittest.main()

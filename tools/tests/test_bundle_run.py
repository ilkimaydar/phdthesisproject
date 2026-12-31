"""bundle_nb.py and run_nb.py: pack files, read results back, refuse bad paths, run a notebook as a program."""
import base64
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
import zlib

TOOLS = pathlib.Path(__file__).resolve().parents[1]


def run(cwd, tool, *args):
    return subprocess.run([sys.executable, "-B", str(TOOLS / tool), *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")


def notebook(sources, outputs=()):
    cells = [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s.splitlines(keepends=True)} for s in sources]
    if outputs:
        cells[-1]["outputs"] = [{"output_type": "stream", "name": "stdout", "text": list(outputs)}]
    return {"nbformat": 4, "nbformat_minor": 5, "metadata": {}, "cells": cells}


def block(path, data, sha=None):
    body = base64.b64encode(zlib.compress(data, 9)).decode()
    return "<<<FILE %s %s %d >>>\n%s\n<<<END>>>\n" % (path, sha or hashlib.sha256(data).hexdigest(), len(data), body)


class BundleTest(unittest.TestCase):
    def test_make_packs_files_and_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            (tmp / "src").mkdir()
            (tmp / "src" / "job.py").write_text("print('hi')\n", encoding="utf-8")
            done = run(tmp, "bundle_nb.py", "make", "out.ipynb", "--files", "src/*.py", "--run", "python src/job.py", "--collect", "res/*.json")
            self.assertEqual(done.returncode, 0, done.stderr)
            nb = json.loads((tmp / "out.ipynb").read_text(encoding="utf-8"))
            text = "".join("".join(c["source"]) for c in nb["cells"])
            self.assertIn("src/job.py", text)
            self.assertIn("!cd /content/work && python src/job.py", text)
            self.assertIn('"res/*.json"', text)

    def test_collect_checks_sum_and_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            out = block("res/a.json", b'{"a": 1}') + block("res/b.json", b"changed", sha="0" * 64) + block("../escape.txt", b"no") + "COLLECT DONE\n"
            (tmp / "back.ipynb").write_text(json.dumps(notebook(["pass"], [out])), encoding="utf-8")
            done = run(tmp, "bundle_nb.py", "collect", "back.ipynb", "--into", "got")
            self.assertEqual(done.returncode, 1, done.stdout)
            self.assertEqual((tmp / "got" / "res" / "a.json").read_bytes(), b'{"a": 1}')
            self.assertFalse((tmp / "got" / "res" / "b.json").exists())
            self.assertFalse((tmp / "escape.txt").exists())
            self.assertIn("1 files saved, 2 broken", done.stdout)


class RunTest(unittest.TestCase):
    def test_runs_cells_with_new_values(self):
        cells = ["%%writefile helper.py\nDOUBLE = 2\n",
                 "SEEDS = 1\nfrom helper import DOUBLE\n!echo from-the-shell\nprint('seeds', SEEDS * DOUBLE)\n",
                 "if SEEDS % 2 == 0:\n    print('even', SEEDS\n          != 3)\n"]
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            (tmp / "n.ipynb").write_text(json.dumps(notebook(cells)), encoding="utf-8")
            done = run(tmp, "run_nb.py", "n.ipynb", "work", "SEEDS=4")
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertIn("from-the-shell", done.stdout)
            self.assertIn("seeds 8", done.stdout)
            self.assertIn("even True", done.stdout)

    def test_python_error_ends_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            (tmp / "n.ipynb").write_text(json.dumps(notebook(["raise ValueError('x')", "print('not reached')"])), encoding="utf-8")
            done = run(tmp, "run_nb.py", "n.ipynb", "work")
            self.assertEqual(done.returncode, 1)
            self.assertNotIn("not reached", done.stdout)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Run the code cells of a notebook as a plain program, for example in the Colab terminal beside another job.

Usage:   python tools/run_nb.py <notebook.ipynb> <working folder> [NAME=value ...] [--stop-on-error]
Example: python tools/run_nb.py sweep.ipynb /content/run1 SEEDS=100 "OUT='results_b'"

- NAME=value replaces a top-level line "NAME = ..." in any cell; the value is Python source.
- A "%%writefile path" cell writes its file into the working folder.
- "!command" lines go to the shell. A failing command is reported and the run goes on, as in a notebook;
  with --stop-on-error it ends the run.
- "%pip ..." lines call this Python's pip. Other "%" lines are skipped and named.
- A Python error ends the run with exit code 1. All other cells share one namespace. Pictures are not kept.

Limits: this is not a kernel. Outputs of bare expressions are not printed, and other IPython magics are not supported.
Run only notebooks you have read: they run with your rights. Standard library only.
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import traceback

MAGIC = re.compile(r"^(\s*)(!(?!=)|%(?=[A-Za-z]))(.*)$")


def translate(source):
    """Turn "!" and "%" lines into calls. Code that is already valid Python is left as it is."""
    try:
        compile(source, "cell", "exec")
        return source
    except SyntaxError:
        pass
    lines = []
    for line in source.split("\n"):
        match = MAGIC.match(line)
        if not match:
            lines.append(line)
            continue
        indent, mark, rest = match.groups()
        name = "__shell__" if mark == "!" else "__magic__"
        lines.append("%s%s(%r)" % (indent, name, rest))
    return "\n".join(lines)


def main():
    args = [a for a in sys.argv[1:] if a != "--stop-on-error"]
    stop = "--stop-on-error" in sys.argv
    if len(args) < 2 or any("=" not in a for a in args[2:]):
        print(__doc__)
        return 2
    notebook, work, values = args[0], args[1], dict(a.split("=", 1) for a in args[2:])
    with open(notebook, encoding="utf-8") as handle:
        cells = ["".join(c["source"]) for c in json.load(handle)["cells"] if c["cell_type"] == "code"]

    def shell(command):
        sys.stdout.flush()
        code = subprocess.run(command, shell=True).returncode
        if code:
            print("## command ended with code %d: %s" % (code, command[:80]), flush=True)
            if stop:
                raise RuntimeError("stopped on a failing command")

    def magic(line):
        if line.split()[0] == "pip":
            shell('"%s" -m %s' % (sys.executable, line))
        else:
            print("## skipped: %" + line, flush=True)

    os.makedirs(work, exist_ok=True)
    os.chdir(work)
    sys.path.insert(0, os.getcwd())
    space = {"__name__": "__main__", "__shell__": shell, "__magic__": magic}
    failed = False
    for number, source in enumerate(cells):
        head = source.lstrip().split("\n", 1)
        print("## CELL", number, flush=True)
        try:
            if head[0].startswith("%%writefile"):
                target = pathlib.Path(head[0].split()[-1])
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(head[1] if len(head) > 1 else "", encoding="utf-8")
                continue
            for name, value in values.items():
                source = re.sub(r"(?m)^%s\s*=.*$" % re.escape(name), lambda _: "%s = %s" % (name, value), source)
            exec(compile(translate(source), "cell_%d" % number, "exec"), space)
        except Exception:
            traceback.print_exc()
            print("## CELL FAILED", number, flush=True)
            failed = True
            break
    print("## END", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

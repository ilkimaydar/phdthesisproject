#!/usr/bin/env python3
"""Pack files and commands into one Colab notebook that needs no Drive mount, and read its results back.

Make:     python tools/bundle_nb.py make <out.ipynb> --files src/*.py data.csv --run "python src/job.py"
              [--collect "results/*.json" ...] [--title TEXT] [--gpu T4|L4|A100|none] [--high-ram]
              [--env NAME=VALUE ...] [--pip "package>=1" ...] [--limit BYTES]
Collect:  python tools/bundle_nb.py collect <the notebook with its outputs, downloaded from Colab> [--into FOLDER]

The files are written to /content/work with their relative paths and PROJECT_ROOT points there. Every command is one
cell in its own process, so memory is freed and a failure does not stop the next one. The last cell prints the small
result files as text between markers; Colab saves the notebook with its output, and `collect` turns the printed text
back into files, each checked by sha256. Standard library only.

Limits: the file contents travel inside the notebook, so this is for code and small inputs, not for data sets. File
names must not contain spaces. Read a notebook from someone else before you run it: it runs whatever it carries.
"""
import argparse
import base64
import glob
import hashlib
import json
import pathlib
import re
import sys
import zlib

WRITE = '''import base64, os, zlib
FILES = {files}
for path, blob in FILES.items():
    full = os.path.join("/content/work", path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "wb") as fh:
        fh.write(zlib.decompress(base64.b64decode(blob)))
os.environ.update({env})
print(len(FILES), "files written")
!nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
!free -g | head -2 | tail -1
'''
COLLECT = '''import base64, glob, hashlib, os, zlib
os.chdir("/content/work")
before = set(FILES)
for pattern in {patterns}:
    for path in sorted(glob.glob(pattern, recursive=True)):
        if os.path.isfile(path) and path not in before and os.path.getsize(path) < {limit}:
            data = open(path, "rb").read()
            text = base64.b64encode(zlib.compress(data, 9)).decode()
            print("<<<FILE", path, hashlib.sha256(data).hexdigest(), len(data), ">>>")
            for i in range(0, len(text), 200000):
                print(text[i:i + 200000])
            print("<<<END>>>", flush=True)
print("COLLECT DONE")
'''


def inside(name):
    """True for a relative path that stays inside its folder."""
    path = pathlib.PurePosixPath(name.replace("\\", "/"))
    return not path.is_absolute() and ".." not in path.parts and ":" not in path.parts[0]


def cell(kind, source):
    c = {"cell_type": kind, "metadata": {}, "source": source.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    return c


def make(a):
    files = {}
    for pattern in a.files:
        for name in sorted(glob.glob(pattern, recursive=True)):
            path = pathlib.Path(name)
            if not path.is_file():
                continue
            if not inside(path.as_posix()):
                sys.exit("give paths below the current folder: %s" % name)
            files[path.as_posix()] = base64.b64encode(zlib.compress(path.read_bytes(), 9)).decode()
    if not files:
        sys.exit("no files found")
    env = {"PROJECT_ROOT": "/content/work", "PYTHONUNBUFFERED": "1", **dict(e.split("=", 1) for e in a.env)}
    cells = [cell("markdown", "# %s\n\nSelf-contained: the code is inside, no Drive mount. Made by tools/bundle_nb.py.\n" % a.title),
             cell("code", WRITE.format(files=json.dumps(files), env=json.dumps(env)))]
    if a.pip:
        cells.append(cell("code", "%pip install -q " + " ".join('"%s"' % p for p in a.pip)))
    for command in a.run:
        cells.append(cell("code", "!cd /content/work && " + command))
    cells.append(cell("code", COLLECT.format(patterns=json.dumps(a.collect), limit=a.limit)))
    colab = {"provenance": []}
    metadata = {"colab": colab, "kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"}}
    if a.gpu != "none":
        metadata["accelerator"] = "GPU"
        colab["gpuType"] = a.gpu
    if a.high_ram:
        colab["machine_shape"] = "hm"
    notebook = {"nbformat": 4, "nbformat_minor": 0, "cells": cells, "metadata": metadata}
    out = pathlib.Path(a.notebook)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(notebook), encoding="utf-8", newline="\n")
    print(out, "|", len(files), "files |", len(a.run), "commands |", round(out.stat().st_size / 1e6, 2), "MB")
    return 0


def collect(a):
    notebook = json.loads(pathlib.Path(a.notebook).read_text(encoding="utf-8"))
    text = "".join("".join(o.get("text", [])) for c in notebook["cells"] for o in c.get("outputs", []) if o.get("output_type") == "stream")
    got = bad = 0
    for path, sha, size, body in re.findall(r"<<<FILE (\S+) ([0-9a-f]{64}) (\d+) >>>\n(.*?)<<<END>>>", text, flags=re.S):
        if not inside(path):
            print("REFUSED", path, "(would be written outside the target folder)")
            bad += 1
            continue
        try:
            data = zlib.decompress(base64.b64decode(re.sub(r"\s+", "", body)))
        except (ValueError, zlib.error) as exc:
            print("BROKEN", path, exc)
            bad += 1
            continue
        if hashlib.sha256(data).hexdigest() != sha or len(data) != int(size):
            print("BROKEN", path, "checksum")
            bad += 1
            continue
        full = pathlib.Path(a.into) / path
        full.parent.mkdir(parents=True, exist_ok=True)
        if full.exists() and full.read_bytes() != data:
            full = full.with_name(full.stem + ".from_notebook" + full.suffix)
        full.write_bytes(data)
        print("saved", full, len(data))
        got += 1
    done = "COLLECT DONE" in text
    print(got, "files saved,", bad, "broken |", "complete" if done else "the collect cell has not finished")
    return 0 if done and not bad else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("make", "collect"))
    parser.add_argument("notebook")
    parser.add_argument("--title", default="Bundle")
    parser.add_argument("--gpu", default="T4")
    parser.add_argument("--high-ram", action="store_true")
    parser.add_argument("--files", nargs="*", default=[])
    parser.add_argument("--run", nargs="*", default=[])
    parser.add_argument("--collect", nargs="*", default=[])
    parser.add_argument("--env", nargs="*", default=[])
    parser.add_argument("--pip", nargs="*", default=[])
    parser.add_argument("--limit", type=int, default=12000000)
    parser.add_argument("--into", default=".")
    args = parser.parse_args()
    return (make if args.what == "make" else collect)(args)


if __name__ == "__main__":
    sys.exit(main())

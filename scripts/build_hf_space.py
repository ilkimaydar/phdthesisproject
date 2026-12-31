#!/usr/bin/env python3
"""Turn a built site/ folder into a flat static Hugging Face Space folder.

Usage: python scripts/build_hf_space.py <site_dir> <output_dir>
Flat layout (the Space upload page takes plain files): every page, every file of assets/ and data/, and a README.md
with the Space card (front matter: sdk static, license mit). Paths inside the pages and scripts are rewritten.
"""
import pathlib
import re
import sys

README = """---
title: Physical visual attacks on vehicle cameras (PhD research)
emoji: 🚗
colorFrom: blue
colorTo: gray
sdk: static
pinned: false
license: mit
short_description: Visual attacks on vehicle cameras - PhD research
---

# Physical visual attacks on vehicle cameras

Static mirror of the project website: literature map, research design and, where present, data guide and tools. Work in progress; nothing here is peer reviewed.

Experiments on real recordings are under way; code and results are released together with each paper.

- Source, catalogs and scripts: https://github.com/ilkimaydar/phdthesisproject
- Same site on GitHub Pages: https://ilkimaydar.github.io/phdthesisproject/
"""


def flatten(text):
    text = re.sub(r'((?:href|src)=")(?:assets|data)/', r"\1", text)
    return text.replace("fetch('data/", "fetch('")


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    site, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    sources = sorted(site.glob("*.html")) + sorted((site / "assets").glob("*")) + sorted((site / "data").glob("*"))
    for source in sources:
        if not source.is_file() or source.name == "desktop.ini":
            continue
        if source.suffix in (".html", ".js"):
            (out / source.name).write_text(flatten(source.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        else:
            (out / source.name).write_bytes(source.read_bytes())
    (out / "README.md").write_text(README, encoding="utf-8", newline="\n")
    print("files: " + ", ".join(f"{p.name} {p.stat().st_size}" for p in sorted(out.iterdir())))
    return 0


if __name__ == "__main__":
    sys.exit(main())

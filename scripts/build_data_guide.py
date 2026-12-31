#!/usr/bin/env python3
"""Check data-guide/datasets.csv and write data-guide/README.md from it.

Usage: python scripts/build_data_guide.py [repository folder]
Columns: id, group, name, recorded, size, labels, camera, licence, licence_read (YYYY-MM-DD or empty), access, url,
source. Write "Unknown" where nothing is known; leave no field empty except licence_read. Standard library only.
"""
import csv
import pathlib
import re
import sys

FIELDS = ["id", "group", "name", "recorded", "size", "labels", "camera", "licence", "licence_read", "access", "url", "source"]
ISSUES = "https://github.com/ilkimaydar/phdthesisproject/issues/new/choose"


def problems_of(rows, fields):
    found = []
    if fields != FIELDS:
        found.append("columns must be: " + ", ".join(FIELDS))
        return found
    seen = set()
    for number, row in enumerate(rows, 2):
        name = row["id"] or "line %d" % number
        if not re.match(r"^[a-z0-9-]+$", row["id"] or ""):
            found.append("%s: id must use a-z, 0-9 and -" % name)
        if row["id"] in seen:
            found.append("%s: id used twice" % name)
        seen.add(row["id"])
        empty = [k for k in FIELDS if k != "licence_read" and not (row[k] or "").strip()]
        if empty or None in row:
            found.append("%s: empty or extra fields: %s" % (name, ", ".join(empty)))
        if not (row["url"] or "").startswith("https://"):
            found.append("%s: url must start with https://" % name)
        if row["licence_read"] and not re.match(r"^\d{4}-\d\d-\d\d$", row["licence_read"]):
            found.append("%s: licence_read must be a date YYYY-MM-DD or empty" % name)
    return found


def cell(text):
    return text.replace("|", "\\|")


def licence(row):
    return "%s (%s)" % (row["licence"], "read " + row["licence_read"] if row["licence_read"] else "licence text not read")


def markdown(rows):
    groups = list(dict.fromkeys(row["group"] for row in rows))
    out = ["# Public recordings for light, night and camera-attack research", "",
           "%d public data sets: what was recorded, how much, with which labels and camera, under which licence, and how to get it." % len(rows), "",
           "> **Read the licence at the source before you use, share or publish anything.** The licence entries are short notes of "
           "what was found on the date shown, not legal advice. \"Unknown\" means that no statement was found. Sizes and access can change.", "",
           "The same table as [datasets.csv](datasets.csv), and searchable on the "
           "[website](https://ilkimaydar.github.io/phdthesisproject/data.html). Wrong or missing entry? [Open an issue](%s)." % ISSUES, "",
           "## Overview", ""]
    for group in groups:
        out += ["### " + group, "", "| Data set | Licence | Access |", "|---|---|---|"]
        out += ["| [%s](#%s) | %s | %s |" % (cell(r["name"]), r["id"], cell(r["licence"]), cell(r["access"])) for r in rows if r["group"] == group]
        out.append("")
    out += ["## Details", ""]
    for row in rows:
        out += ['<a id="%s"></a>' % row["id"], "", "### " + row["name"], "",
                "| | |", "|---|---|",
                "| Group | %s |" % cell(row["group"]),
                "| Recorded | %s |" % cell(row["recorded"]),
                "| Size | %s |" % cell(row["size"]),
                "| Labels | %s |" % cell(row["labels"]),
                "| Camera | %s |" % cell(row["camera"]),
                "| Licence | %s |" % cell(licence(row)),
                "| Access | %s |" % cell(row["access"]),
                "| Link | <%s> |" % row["url"],
                "| Facts from | %s |" % cell(row["source"]),
                ""]
    return "\n".join(out).rstrip() + "\n"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) > 2 or (len(sys.argv) == 2 and sys.argv[1].startswith("-")):
        print(__doc__)
        return 2
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) == 2 else pathlib.Path(__file__).resolve().parent.parent
    folder = root / "data-guide"
    with open(folder / "datasets.csv", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fields = reader.fieldnames
    found = problems_of(rows, fields)
    if found:
        print("\n".join(found))
        return 1
    (folder / "README.md").write_text(markdown(rows), encoding="utf-8", newline="\n")
    print("data guide: %d data sets -> data-guide/README.md" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())

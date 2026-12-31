#!/usr/bin/env python3
"""Build the static website of this repository.

Usage: python scripts/build_site.py <output_dir> [--labels LIT_A1,LIT_A2,...]

Reads catalog/, work/OA_RESOLVE/, exp/P2_map/coding_final.tsv, data-guide/datasets.csv and tools/. Writes the HTML
pages, assets/, data/ and .nojekyll. Every number on the pages is counted here from those files. A page for the data
guide or the tools is written only when the folder exists. No external fonts, scripts or trackers. Light design only.
Standard library only.
"""
import csv
import datetime
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "https://github.com/ilkimaydar/phdthesisproject"
SPACE = "https://huggingface.co/spaces/ilkimaydar/phdthesisproject"
STATUS = "Experiments on real recordings are under way; code and results are released together with each paper."
SITE_NAME = "Physical visual attacks on vehicle cameras"

TOPICS = {
    "LIT_A1": ("appearance", "Object appearance: patches, stickers, camouflage"),
    "LIT_A2": ("shadows", "Shadows"),
    "LIT_A3": ("reflections", "Reflections, lasers and infrared"),
    "LIT_A4": ("lighting", "Lighting: projection, exposure, flicker"),
    "LIT_A5": ("frames", "Changes across video frames"),
    "LIT_X1": ("surveys", "Surveys and systematizations"),
    "LIT_X2": ("datasets", "Datasets and benchmarks"),
    "LIT_X3": ("code", "Open code and small models"),
    "LIT_X4": ("explain", "Explainable attack detection"),
    "LIT_X5": ("light", "Lightweight and embedded detection"),
    "LIT_X6": ("calib", "Calibration and abstention"),
    "LIT_X7": ("night", "Night, low visibility, adverse weather"),
    "LIT_X8": ("evaluation", "Evaluation methodology"),
    "LIT_X9": ("system", "System-level impact and simulation"),
    "LIT_X10": ("context", "Cross-sensor and context consistency"),
    "LIT_X11": ("phantom", "Phantom and fabricated objects"),
    "LIT_X12": ("signs", "Traffic-sign priors and sign-specific defenses"),
    "LIT_X13": ("monitor", "Runtime monitoring of perception"),
    "LIT_X14": ("targets", "Lanes, traffic lights, pedestrians, vehicles"),
    "DECK_SRC": ("background", "Background sources"),
    "LIT_IEEE": ("ieee", "IEEE Xplore search pass"),
    "EMBED_1": ("embedded", "Vehicle computing platforms and latency budgets"),
    "LIT_OPT": ("optic", "Light and optic attacks"),
    "LIT_OPT2": ("optic", "Light and optic attacks"),
    "LIT_OPT3": ("optic", "Light and optic attacks"),
}

PASSES = {"ieee", "background"}  # search passes, not topics
VERIFIED = ("VERIFIED", "ARXIV_API_VERIFIED")

# Rows of the chart: (family, [(topic key, short label)])
FAMILIES = [
    ("Attack surfaces", [("appearance", "Patches, stickers, camouflage"), ("shadows", "Shadows"),
                         ("reflections", "Reflections, lasers, infrared"), ("lighting", "Projection, exposure, flicker"),
                         ("optic", "Light and optic attacks"), ("frames", "Changes across frames"),
                         ("phantom", "Phantom objects"), ("signs", "Traffic-sign priors and defenses"),
                         ("targets", "Lanes, lights, people, vehicles")]),
    ("Detection and defense", [("explain", "Explainable detection"), ("light", "Lightweight and embedded"),
                               ("calib", "Calibration and abstention"), ("monitor", "Runtime monitoring"),
                               ("context", "Cross-sensor and context")]),
    ("Conditions, evaluation, systems", [("night", "Night and bad weather"), ("evaluation", "Evaluation methods"),
                                         ("system", "System-level impact"), ("embedded", "Vehicle computing and latency")]),
    ("Resources", [("datasets", "Datasets and benchmarks"), ("code", "Open code and small models"), ("surveys", "Surveys")]),
    ("Other search passes", [("ieee", "IEEE Xplore pass"), ("background", "Background sources")]),
]

CLOSEST = {
    "shadows": ["P2-P228", "P2-P230", "P2-P208"],
    "reflections": ["P2-P338", "P2-P309"],
    "lighting": ["P2-P431", "P2-P403", "P2-P406"],
    "frames": ["P2-P511", "P2-P512", "P2-P501"],
}

DESIGNS = [
    {
        "key": "appearance", "n": 1, "name": "Object appearance",
        "title": "Viewpoint-aware structural disagreement",
        "idea": "Low-cost evidence that an object's geometry and the detector's output disagree, without rebuilding the whole image.",
        "cue": "Contour, edges, sign shape, local colour and texture of the object region",
        "check": "Align the object region, track viewpoint and scale, compare the contour with the box and the label",
        "module": "Viewpoint-conditioned shape and detector mismatch with calibrated uncertainty",
        "open": ["Does class-specific contour consistency add signal against natural-looking patches, beyond texture?",
                 "Can a tiny head generalize across viewing angles?"],
        "limit": "Severe occlusion or artistic signs may destroy the geometric evidence; abstentions must be reported.",
    },
    {
        "key": "shadows", "n": 2, "name": "Shadows",
        "title": "Physics-gated temporal shadow evidence",
        "idea": "Check whether shadow movement is physically plausible before treating a detector failure as an attack.",
        "cue": "Shadow mask and edges, motion and a light-direction proxy",
        "check": "Align the shadow to the sign, correct for camera motion, estimate the plausible change",
        "module": "Shadow and geometry consistency residual with a reliability gate",
        "open": ["Can a physical reliability gate lower false positives on tree and cloud shadows?",
                 "Can it detect temporally coherent attack shadows?"],
        "limit": "Physically plausible malicious shadows may be indistinguishable from benign ones in RGB alone.",
    },
    {
        "key": "reflections", "n": 3, "name": "Reflections",
        "title": "View-conditioned light consistency",
        "idea": "Detect suspicious object responses to changing view and illumination without assuming every reflection is malicious.",
        "cue": "Specular regions and saturation, camera motion and a light proxy",
        "check": "Track the reflected region, contrast it with the nearby surface, estimate exposure drift",
        "module": "View-conditioned reflection residual with a confidence or abstain output",
        "open": ["Do low-cost view and illumination constraints reject natural highlights while detecting visible reflected-light attacks?"],
        "limit": "An RGB camera with an infrared-cut filter may not see an infrared attack; sensor assumptions must be stated.",
    },
    {
        "key": "lighting", "n": 4, "name": "Lighting",
        "title": "Global-local exposure and flicker test",
        "idea": "Combine local-versus-global illumination residuals with temporal flicker patterns under a fixed compute budget.",
        "cue": "Global luminance trend, local residuals and stripe cues",
        "check": "Normalize exposure drift, track local light change, estimate flicker consistency",
        "module": "Exposure-aware local light anomaly score with a temporal flicker gate",
        "open": ["Can a tiny exposure-flicker detector identify projected attacks without flagging normal headlight and auto-exposure changes?"],
        "limit": "Rolling-shutter and frame-rate aliasing can hide or imitate flicker; tests must cover several sensors.",
    },
    {
        "key": "frames", "n": 5, "name": "Changes across video frames",
        "title": "Bounded causal multi-cue evidence",
        "idea": "Lightweight sequential disagreement scoring with measured latency and an explicit insufficient-evidence state.",
        "cue": "Optical flow, local light and appearance consistency across recent frames",
        "check": "Align recent frames, extract trajectory and cue gaps, check quality and occlusion",
        "module": "Causal evidence accumulation with bounded frame memory",
        "open": ["Can bounded multi-cue evidence improve recall or warning time for unseen attacks while keeping a fixed false-alarm rate?"],
        "limit": "Prior work already uses temporal and physical consistency; any gain has to be shown as a controlled increment.",
    },
]

QUESTION = ("A sticker, a shadow, a reflection or a projected light can make a vehicle's camera miss a sign, read it wrongly, "
            "or see something that is not there. This PhD research asks whether cheap, explainable checks around an unchanged "
            "detector can notice such attacks, also at night and in bad weather.")

TOOLS = [
    ("bundle_nb.py", "Colab notebooks that carry their code",
     "Run scripts on a Colab machine without mounting Drive, and get the small result files back with checksums.",
     'python tools/bundle_nb.py make run.ipynb --files src/*.py --run "python src/job.py" --collect "results/*.json"'),
    ("run_nb.py", "A notebook as a plain program",
     "Run the cells of a notebook in a terminal, beside other jobs, with values changed from the command line.",
     "python tools/run_nb.py run.ipynb work SEEDS=100"),
    ("md_to_docx.py", "Markdown to Word",
     "Turn plans and reports written in Markdown into one tidy Word document. Word itself is optional.",
     'python tools/md_to_docx.py report.docx "Title" notes.md --no-word'),
    ("make_conf_paper.py", "IEEE-style conference paper from marked text",
     "Build a two-column Word paper with tables, native charts and references from a Markdown source and your copy of the IEEE template.",
     "python tools/make_conf_paper.py build my-paper --template ieee-template.docx --no-measure"),
    ("make_refs.py", "Reference strings from DOIs and arXiv numbers",
     "Fetch Crossref and arXiv records, pace the requests, and print IEEE-style reference lines.",
     "python tools/make_refs.py 10.1109/cvpr.2018.00175 1707.08945"),
    ("number_gate.py", "Every number has a source",
     "Fail when a number in the paper is not listed in a ledger that says where it comes from.",
     "python tools/number_gate.py tools/examples/paper"),
    ("abstract_vs_tables.py", "Abstract numbers against the tables",
     "Find numbers of the abstract and introduction that stand in no table, caption or results text.",
     "python tools/abstract_vs_tables.py tools/examples/paper/paper.md"),
]

NEWS = [  # (ISO date, text, folder that must exist for the line to be true)
    ("2026-12-30", "New design of the site and the README, with a chart of the literature by year and topic.", ""),
    ("2026-12-30", "Guide to public data sets for light, night and camera-attack research added.", "data-guide"),
    ("2026-12-30", "Reusable research tools released, with tests.", "tools"),
    ("2026-12-10", "Mapping study of light-based attacks (coding tables and analysis script) and simulator extensions released.", ""),
    ("2026-12-10", "24 papers on infrared and cross-modal light attacks added to the literature map.", ""),
    ("2026-11-28", "48 peer-reviewed papers on light and optic attacks, defenses and harmless look-alikes added.", ""),
    ("2026-11-19", "First public version: research overview, literature map and website.", ""),
]


def esc(text):
    return html.escape(str(text), quote=True)


def norm(text):
    return re.sub(r"[^a-z0-9]+", "", str(text or "").lower())


def load_papers(labels=None, root=ROOT):
    manifest = {}
    path = root / "work" / "OA_RESOLVE" / "oa_manifest.csv"
    if path.exists():
        with open(path, encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                if row.get("pdf_url"):
                    manifest[row["paper_id"]] = row["pdf_url"]
    merged, order = {}, []
    for csv_path in sorted((root / "catalog").glob("P2_*_catalog.csv")):
        label = csv_path.stem[3:-8]
        if label not in TOPICS or (labels and label not in labels):
            continue
        topic = TOPICS[label][0]
        with open(csv_path, encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                doi = (row.get("doi") or "").strip().lower()
                arxiv = (row.get("arxiv_id") or "").strip()
                key = "doi:" + doi if doi else ("arxiv:" + arxiv if arxiv else "title:" + norm(row.get("title")))
                if key in merged:
                    item = merged[key]
                    if topic not in item["topics"]:
                        item["topics"].append(topic)
                    item["ids"].append(row["paper_id"])
                    if not item["oa_pdf"] and manifest.get(row["paper_id"]):
                        item["oa_pdf"] = manifest[row["paper_id"]]
                    if item["verification"] not in VERIFIED and row.get("verification_status", "") in VERIFIED:
                        item["verification"] = row["verification_status"]
                    continue
                merged[key] = {
                    "id": row["paper_id"], "ids": [row["paper_id"]], "topics": [topic],
                    "title": row.get("title", ""), "first_author": row.get("first_author", ""), "venue": row.get("venue", ""),
                    "year": row.get("year", ""), "role": row.get("role", ""), "relevance": row.get("relevance", ""),
                    "key_idea": row.get("key_idea", ""), "method": row.get("method", ""),
                    "peer_review": row.get("peer_review", ""), "verification": row.get("verification_status", "UNVERIFIED"),
                    "doi": doi, "arxiv": arxiv, "url": row.get("url", ""), "oa_pdf": manifest.get(row["paper_id"], ""),
                }
                order.append(key)
    return [merged[k] for k in order]


def mapping_records(root=ROOT):
    path = root / "exp" / "P2_map" / "coding_final.tsv"
    if not path.exists():
        return 0
    with open(path, encoding="utf-8", newline="") as handle:
        return sum(1 for row in csv.DictReader(handle, delimiter="\t") if row.get("include") == "Y")


def dataset_rows(root=ROOT):
    path = root / "data-guide" / "datasets.csv"
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def tool_files(root=ROOT):
    folder = root / "tools"
    return sorted(p.name for p in folder.glob("*.py")) if folder.is_dir() else []


def stats(root=ROOT, labels=None, papers=None):
    """Numbers shown in the README and on the site, all counted from the files."""
    papers = load_papers(labels, root) if papers is None else papers
    topics = {t for p in papers for t in p["topics"]} - PASSES
    return {"papers": len(papers),
            "verified": sum(1 for p in papers if p["verification"] in VERIFIED),
            "open_pdf": sum(1 for p in papers if p["oa_pdf"]),
            "topics": len(topics), "records": mapping_records(root),
            "datasets": len(dataset_rows(root)), "tools": len(tool_files(root))}


# ---------------------------------------------------------------- chart: papers by year and topic
SCALE = [(2, "#e3eef7", "#16202e"), (4, "#c2dcf0", "#16202e"), (7, "#95c3e4", "#16202e"),
         (12, "#0072B2", "#ffffff"), (10 ** 9, "#004a75", "#ffffff")]


def year_buckets(papers, this_year):
    years = [int(p["year"]) for p in papers if str(p["year"]).isdigit()]
    last = min(max(years), this_year) if years else this_year
    first = last - 8
    names = ["to %d" % (first - 1)] + [str(y) for y in range(first, last)] + ["%d+" % last]

    def index(year):
        return 0 if year < first else min(year, last) - first + 1

    return names, index


def chart(papers, this_year):
    """(inline SVG, HTML table with the same numbers)."""
    names, index = year_buckets(papers, this_year)
    columns = len(names)
    per_year, cells = [0] * columns, {}
    for p in papers:
        if not str(p["year"]).isdigit():
            continue
        c = index(int(p["year"]))
        per_year[c] += 1
        for t in p["topics"]:
            cells.setdefault(t, [0] * columns)[c] += 1
    families = [(name, [(k, label) for k, label in rows if k in cells]) for name, rows in FAMILIES]
    families = [f for f in families if f[1]]

    left, cw, rh, head_h = 236, 50, 23, 28
    bars_h, grid_top = 92, 140
    width = left + columns * cw + 62
    height = grid_top + sum(head_h + len(rows) * rh for _, rows in families) + 8
    out = ['<svg viewBox="0 0 %d %d" role="group" aria-label="Number of papers by topic and publication year" '
           'font-family="system-ui, sans-serif" font-size="12.5">' % (width, height)]
    peak = max(per_year) or 1
    out.append('<text x="0" y="%d" font-weight="700" fill="#16202e">Papers per year</text>' % (bars_h - 6))
    out.append('<text x="0" y="%d" fill="#516072">each paper counted once</text>' % (bars_h + 12))
    for c, value in enumerate(per_year):
        h = round(value / peak * (bars_h - 6), 1)
        x = left + c * cw
        out.append('<rect x="%d" y="%.1f" width="%d" height="%.1f" rx="3" fill="#E69F00"/>' % (x + 8, bars_h + 18 - h, cw - 16, h))
        out.append('<text x="%d" y="%.1f" text-anchor="middle" fill="#16202e">%d</text>' % (x + cw / 2, bars_h + 13 - h, value))
    for c, name in enumerate(names):
        out.append('<text x="%d" y="%d" text-anchor="middle" fill="#516072" font-weight="600">%s</text>' % (left + c * cw + cw / 2, grid_top - 6, esc(name)))
    out.append('<text x="%d" y="%d" text-anchor="end" fill="#516072" font-weight="600">All</text>' % (width - 6, grid_top - 6))
    y = grid_top
    for family, rows in families:
        out.append('<line x1="0" y1="%d" x2="%d" y2="%d" stroke="#e2e7ee"/>' % (y + 4, width, y + 4))
        out.append('<text x="0" y="%d" font-size="11.5" font-weight="700" letter-spacing="0.8" fill="#005A8E">%s</text>' % (y + 21, esc(family.upper())))
        y += head_h
        for key, label in rows:
            out.append('<a href="literature.html#topic=%s"><text x="0" y="%d" fill="#005A8E">%s</text></a>' % (key, y + 15, esc(label)))
            for c, value in enumerate(cells[key]):
                x = left + c * cw
                if not value:
                    out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="3" fill="#f5f7fb"/>' % (x + 1, y + 1, cw - 2, rh - 2))
                    continue
                fill, ink = next((f, i) for limit, f, i in SCALE if value <= limit)
                out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="3" fill="%s"/>' % (x + 1, y + 1, cw - 2, rh - 2, fill))
                out.append('<text x="%d" y="%d" text-anchor="middle" fill="%s">%d</text>' % (x + cw / 2, y + 16, ink, value))
            out.append('<text x="%d" y="%d" text-anchor="end" fill="#16202e" font-weight="700">%d</text>' % (width - 6, y + 16, sum(cells[key])))
            y += rh
    out.append("</svg>")

    head = "".join('<th scope="col">%s</th>' % esc(n) for n in names)
    body = "".join('<tr><th scope="row">%s</th>%s<td>%d</td></tr>' % (esc(label), "".join("<td>%d</td>" % v for v in cells[key]), sum(cells[key]))
                   for _, rows in families for key, label in rows)
    body += '<tr><th scope="row">Papers per year</th>%s<td>%d</td></tr>' % ("".join("<td>%d</td>" % v for v in per_year), sum(per_year))
    table = ('<table class="numbers"><caption>Papers by topic and publication year. A paper can have several topics.</caption>'
             '<thead><tr><th scope="col">Topic</th>%s<th scope="col">All</th></tr></thead><tbody>%s</tbody></table>' % (head, body))
    return "".join(out), table


# ---------------------------------------------------------------- drawings
ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
<rect width="32" height="32" rx="8" fill="#0f1b2d"/>
<circle cx="11" cy="13" r="8" fill="#E69F00" opacity="0.28"/>
<circle cx="11" cy="13" r="3.4" fill="#ffb000"/>
<path d="M7 29 C11 20 17 15 29 13" fill="none" stroke="#9fb4d3" stroke-width="2.4" stroke-linecap="round"/>
<path d="M19 29 C19 23 22 19 29 18" fill="none" stroke="#9fb4d3" stroke-width="2.4" stroke-linecap="round"/>
</svg>
"""

HERO = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 440" width="640" height="440">
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1424"/><stop offset="1" stop-color="#243a5a"/></linearGradient>
<linearGradient id="road" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16243a"/><stop offset="1" stop-color="#2a3a54"/></linearGradient>
<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#ffc24d" stop-opacity="0.95"/><stop offset="0.3" stop-color="#E69F00" stop-opacity="0.5"/><stop offset="1" stop-color="#E69F00" stop-opacity="0"/></radialGradient>
<radialGradient id="beam" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#dbe8ff" stop-opacity="0.28"/><stop offset="1" stop-color="#dbe8ff" stop-opacity="0"/></radialGradient>
</defs>
<rect width="640" height="440" fill="url(#sky)"/>
<g fill="#dbe6f7">
<circle cx="52" cy="46" r="1.4"/><circle cx="128" cy="92" r="1"/><circle cx="206" cy="34" r="1.2"/><circle cx="300" cy="72" r="1"/>
<circle cx="372" cy="28" r="1.5"/><circle cx="452" cy="86" r="1"/><circle cx="540" cy="44" r="1.3"/><circle cx="600" cy="112" r="1"/>
<circle cx="84" cy="142" r="0.9"/><circle cx="262" cy="128" r="0.9"/>
</g>
<path d="M0 214 C70 176 130 196 196 188 C262 180 318 150 392 170 C424 178 446 200 476 214 L0 214 Z" fill="#1a2a44"/>
<path d="M352 208 C420 190 452 118 540 112 C590 110 616 138 640 134 L640 238 L352 238 Z" fill="#132238"/>
<rect y="214" width="640" height="226" fill="#101c2f"/>
<path d="M22 440 C96 320 222 248 352 222 C452 204 546 212 640 214 L640 224 C556 222 468 232 432 262 C392 296 438 376 512 440 Z" fill="url(#road)"/>
<ellipse cx="290" cy="420" rx="220" ry="110" fill="url(#beam)"/>
<path d="M22 440 C96 320 222 248 352 222 C452 204 546 212 640 214" fill="none" stroke="#8ea3c4" stroke-width="3"/>
<path d="M512 440 C438 376 392 296 432 262 C468 232 556 222 640 224" fill="none" stroke="#8ea3c4" stroke-width="3"/>
<path d="M266 440 C272 340 322 262 404 238 C472 218 560 218 640 219" fill="none" stroke="#e8eefb" stroke-width="5" stroke-dasharray="26 20" opacity="0.85"/>
<ellipse cx="190" cy="262" rx="140" ry="104" fill="url(#glow)"/>
<path d="M-14 414 C55 307 188 222 343 196 C444 179 540 188 640 192 L640 196 C540 193 445 185 345 205 C193 234 62 320 -5 428 Z" fill="#7c8fae"/>
<g fill="none" stroke="#7c8fae" stroke-linecap="round">
<path d="M14 388 v52 M62 326 v44 M124 276 v38 M196 238 v32 M272 213 v26 M352 199 v21 M436 189 v17 M536 190 v15" stroke-width="5"/>
</g>
<path d="M132 278 C160 258 190 242 222 230" fill="none" stroke="#ffc24d" stroke-width="10" stroke-linecap="round"/>
<g fill="#ffc24d"><circle cx="124" cy="284" r="3.5"/><circle cx="272" cy="218" r="3"/><circle cx="352" cy="204" r="2.5"/></g>
<g>
<path d="M548 262 v98" stroke="#8ea3c4" stroke-width="7" stroke-linecap="round"/>
<circle cx="548" cy="232" r="34" fill="#0072B2" stroke="#e8eefb" stroke-width="4"/>
<path d="M548 252 v-31 m-12 12 l12 -14 l12 14" fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="556" y="236" width="20" height="16" rx="2" fill="#E69F00" transform="rotate(14 566 244)"/>
<rect x="504" y="188" width="88" height="88" rx="4" fill="none" stroke="#2fd3a4" stroke-width="3" stroke-dasharray="12 7"/>
<rect x="504" y="164" width="56" height="23" rx="4" fill="#009E73"/>
<text x="532" y="180" font-family="system-ui, sans-serif" font-size="14" font-weight="700" fill="#ffffff" text-anchor="middle">sign?</text>
</g>
</svg>
"""

CARD_ICONS = {
    "map": '<path d="M6 8h20M6 16h20M6 24h12" stroke="#0072B2" stroke-width="3" stroke-linecap="round"/><circle cx="26" cy="24" r="4" fill="#E69F00"/>',
    "data": '<ellipse cx="16" cy="8" rx="11" ry="4" fill="none" stroke="#0072B2" stroke-width="2.6"/><path d="M5 8v16c0 2.2 4.9 4 11 4s11-1.8 11-4V8M5 16c0 2.2 4.9 4 11 4s11-1.8 11-4" fill="none" stroke="#0072B2" stroke-width="2.6"/>',
    "tools": '<path d="M11 9l-7 7 7 7M21 9l7 7-7 7" fill="none" stroke="#0072B2" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><path d="M18 7l-4 18" stroke="#E69F00" stroke-width="3" stroke-linecap="round"/>',
    "study": '<rect x="5" y="5" width="22" height="22" rx="3" fill="none" stroke="#0072B2" stroke-width="2.6"/><path d="M5 13h22M13 13v14" stroke="#0072B2" stroke-width="2.6"/><rect x="16" y="17" width="8" height="6" fill="#009E73"/>',
    "sim": '<path d="M4 27C8 16 16 9 29 7" fill="none" stroke="#0072B2" stroke-width="3" stroke-linecap="round"/><path d="M17 28c0-6 5-11 12-12" fill="none" stroke="#0072B2" stroke-width="3" stroke-linecap="round"/><circle cx="11" cy="14" r="4" fill="#E69F00"/>',
}


def icon(name):
    return '<svg class="icon" viewBox="0 0 32 32" aria-hidden="true" focusable="false">%s</svg>' % CARD_ICONS[name]


# ---------------------------------------------------------------- style and scripts
CSS = """
:root{--ink:#16202e;--muted:#4f5d70;--line:#e2e7ee;--soft:#f5f7fb;--blue:#0072B2;--blue-ink:#005A8E;--blue-soft:#e6f1f9;--amber:#E69F00;--amber-ink:#6f4b00;--amber-soft:#fff5df;--green-ink:#00684c;--green-soft:#e3f5ee;--radius:14px}
*{box-sizing:border-box}
html{color-scheme:light;-webkit-text-size-adjust:100%}
body{margin:0;background:#fff;color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
img,svg{max-width:100%;height:auto}
a{color:var(--blue-ink);text-underline-offset:2px}
a:hover{color:var(--blue)}
:focus-visible{outline:3px solid var(--amber);outline-offset:2px;border-radius:4px}
.skip{position:absolute;left:-9999px}
.skip:focus{left:12px;top:12px;z-index:30;background:#fff;padding:8px 14px;border:2px solid var(--blue-ink);border-radius:8px}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
header.site{border-bottom:1px solid var(--line);background:#fff;position:sticky;top:0;z-index:10}
header.site .wrap{display:flex;align-items:center;justify-content:space-between;gap:4px 24px;flex-wrap:wrap;min-height:62px}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;color:var(--ink);text-decoration:none;padding:8px 0}
nav ul{list-style:none;display:flex;flex-wrap:wrap;gap:2px;margin:0;padding:0}
nav a{display:block;padding:8px 11px;border-radius:8px;text-decoration:none;color:var(--muted);font-weight:550;font-size:15px}
nav a:hover{background:var(--soft)}
nav a[aria-current="page"]{color:var(--ink);background:var(--soft);box-shadow:inset 0 -3px 0 var(--amber)}
main{display:block;min-height:60vh}
h1{font-size:clamp(28px,4.6vw,44px);line-height:1.14;letter-spacing:-.015em;margin:10px 0 14px}
h2{font-size:clamp(21px,2.6vw,27px);line-height:1.25;margin:0 0 8px}
h3{font-size:17px;line-height:1.35;margin:0 0 6px}
p{margin:0 0 12px}
.block{padding-top:44px}
.head{padding-top:36px}
.kicker{display:flex;align-items:center;gap:10px;margin:0;font-size:12.5px;font-weight:700;letter-spacing:.11em;text-transform:uppercase;color:var(--blue-ink)}
.kicker::before{content:"";width:28px;height:4px;border-radius:2px;background:var(--amber)}
.lead{font-size:18px;color:var(--muted);max-width:66ch}
.muted{color:var(--muted)}
.small{font-size:14px}
.hero{background:linear-gradient(180deg,#fff,var(--soft));border-bottom:1px solid var(--line);padding:44px 0}
.hero-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px;align-items:center}
.hero figure{margin:0}
.hero img{display:block;width:100%;border-radius:18px;box-shadow:0 18px 40px rgba(15,27,45,.20)}
.actions{display:flex;flex-wrap:wrap;gap:12px;margin:20px 0}
.btn{display:inline-block;padding:11px 18px;border-radius:10px;border:1px solid #cbd4e1;background:#fff;font-weight:650;text-decoration:none;color:var(--ink)}
.btn.primary{background:var(--blue-ink);border-color:var(--blue-ink);color:#fff}
.btn:hover{border-color:var(--blue-ink)}
.btn.primary:hover{background:#00466f;color:#fff}
.status{border-left:4px solid var(--amber);background:var(--amber-soft);padding:11px 15px;border-radius:0 10px 10px 0;font-size:15px;color:#4a3300;max-width:66ch;margin:0}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:16px 0 8px;padding:0;list-style:none}
.stats li{border:1px solid var(--line);border-radius:var(--radius);padding:14px 16px;background:#fff}
.stats b{display:block;font-size:30px;line-height:1.15;font-variant-numeric:tabular-nums}
.stats span{color:var(--muted);font-size:14px;line-height:1.35;display:block}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:16px;margin:16px 0 0;padding:0;list-style:none}
.card{position:relative;border:1px solid var(--line);border-radius:var(--radius);padding:18px 20px;background:#fff}
.card.link:hover{border-color:#aebdd3;box-shadow:0 8px 22px rgba(15,27,45,.09)}
.card h3 a{text-decoration:none;color:var(--ink)}
.card.link h3 a::after{content:"";position:absolute;inset:0;border-radius:var(--radius)}
.card p{color:var(--muted);font-size:15px}
.card .go{color:var(--blue-ink);font-weight:650;font-size:14px;margin:0}
.icon{width:34px;height:34px;display:block;margin-bottom:10px}
.scroll{overflow-x:auto;border:1px solid var(--line);border-radius:var(--radius);padding:14px;background:#fff}
.chart svg{display:block;width:100%;min-width:720px;max-width:920px;margin:0 auto;height:auto}
.chart a:hover text,.chart a:focus text{text-decoration:underline}
details{margin:12px 0}
summary{cursor:pointer;color:var(--blue-ink);font-weight:600}
table.numbers{border-collapse:collapse;font-size:13px;min-width:720px;width:100%}
table.numbers caption{text-align:left;color:var(--muted);padding-bottom:6px}
table.numbers th,table.numbers td{border-bottom:1px solid var(--line);padding:4px 6px;text-align:right}
table.numbers th:first-child{text-align:left}
ol.steps{list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:14px 0 22px;padding:0;counter-reset:step}
ol.steps li{counter-increment:step;border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:var(--soft);font-size:14.5px;line-height:1.45}
ol.steps li::before{content:counter(step);display:grid;place-items:center;width:25px;height:25px;border-radius:50%;background:var(--blue-ink);color:#fff;font-size:12.5px;font-weight:700;margin-bottom:8px}
ol.steps b{display:block}
ul.news{list-style:none;padding:0;margin:12px 0 0}
ul.news li{display:grid;grid-template-columns:120px 1fr;gap:14px;padding:10px 0;border-top:1px solid var(--line)}
ul.news time{color:var(--muted);font-variant-numeric:tabular-nums}
.note{border:1px solid #f1d999;background:var(--amber-soft);color:#4a3300;border-radius:10px;padding:12px 15px;font-size:15px;margin:14px 0}
.filters{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:18px 0 12px;padding:16px;border:1px solid var(--line);border-radius:var(--radius);background:var(--soft)}
.filters label{display:flex;flex-direction:column;gap:4px;font-size:13px;font-weight:650;color:var(--muted)}
.filters .wide{grid-column:1/-1}
input,select,button{font:inherit;font-size:15px;color:var(--ink)}
input,select{width:100%;padding:9px 10px;border:1px solid #b9c5d6;border-radius:9px;background:#fff}
button{padding:9px 16px;border-radius:9px;border:1px solid #b9c5d6;background:#fff;cursor:pointer;font-weight:600;align-self:end}
button:hover{border-color:var(--blue-ink)}
.count{font-weight:650;margin:0 0 4px}
ol.papers{list-style:none;margin:0 0 16px;padding:0}
ol.papers li{border-top:1px solid var(--line);padding:16px 0}
ol.papers h3{margin:0 0 2px;font-size:16.5px}
.meta{color:var(--muted);font-size:14px;margin:0}
.sum{margin:6px 0 8px;font-size:15px;max-width:82ch}
.badge{display:inline-block;font-size:12px;line-height:1.5;border-radius:999px;padding:1px 9px;margin:0 6px 4px 0;border:1px solid var(--line);color:var(--muted)}
.badge.ok{color:var(--green-ink);background:var(--green-soft);border-color:#bde3d4}
.badge.pre{color:var(--amber-ink);background:var(--amber-soft);border-color:#f1d999}
.badge.topic{color:var(--blue-ink);background:var(--blue-soft);border-color:#c5def0}
.links{margin:2px 0 0}
.links a{margin-right:16px;font-weight:600;font-size:14px;white-space:nowrap}
.datagrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,430px),1fr));gap:14px;margin:14px 0 30px}
.data{border:1px solid var(--line);border-radius:var(--radius);padding:16px 18px}
.data dl,dl.kv{display:grid;grid-template-columns:96px minmax(0,1fr);gap:5px 12px;margin:10px 0 0;font-size:14.5px}
dt{color:var(--muted);font-weight:600}
dd{margin:0;overflow-wrap:anywhere}
dl.kv{grid-template-columns:150px minmax(0,1fr)}
ul.tight{margin:4px 0;padding-left:20px}
.limit{border-left:3px solid var(--amber);padding:8px 12px;background:var(--amber-soft);font-size:14.5px;margin-top:10px}
.tag{display:inline-block;font-size:12px;font-weight:700;color:var(--blue-ink);background:var(--blue-soft);border-radius:999px;padding:2px 10px;margin-bottom:8px}
.stack{display:grid;grid-template-columns:minmax(0,1fr);gap:16px;margin-top:16px}
pre{background:#0f1b2d;color:#eef3fa;border-radius:10px;padding:12px 14px;overflow-x:auto;font-size:13.5px;line-height:1.5;margin:8px 0}
code{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace;font-size:.93em}
[hidden]{display:none!important}
footer{border-top:1px solid var(--line);margin-top:56px;padding:24px 0 40px;color:var(--muted);font-size:14px;background:var(--soft)}
@media (max-width:900px){.hero-grid{grid-template-columns:minmax(0,1fr);gap:26px}}
@media (max-width:760px){header.site{position:static}nav a{padding:6px 8px;font-size:14px}.hero{padding:28px 0}}
@media (max-width:560px){ul.news li{grid-template-columns:1fr;gap:2px}dl.kv,.data dl{grid-template-columns:1fr;gap:0}dd{margin-bottom:8px}}
@media print{header.site,.filters,#more{display:none}}
"""

LITERATURE_JS = r"""
(function(){
  'use strict';
  var STEP=40;
  var papers=[],topics={},shown=STEP,current=[];
  var ids=['q','topic','role','since','ver','oa','sort'];
  var $=function(id){return document.getElementById(id);};
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function web(u){return /^https?:\/\//i.test(u||'')?u:'';}
  function verified(p){return p.verification==='VERIFIED'||p.verification==='ARXIV_API_VERIFIED';}
  function badge(p){
    if(p.verification==='VERIFIED')return '<span class="badge ok">verified in Crossref</span>';
    if(p.verification==='ARXIV_API_VERIFIED')return '<span class="badge ok">verified in arXiv</span>';
    return '<span class="badge pre">not verified</span>';
  }
  function item(p){
    var links=[],where=[p.first_author,p.venue,p.year].filter(Boolean).map(esc).join(' &middot; ');
    if(p.doi)links.push(['https://doi.org/'+p.doi,'DOI']);
    if(p.arxiv)links.push(['https://arxiv.org/abs/'+p.arxiv,'arXiv']);
    if(web(p.oa_pdf))links.push([p.oa_pdf,'Open PDF']);
    if(!links.length&&web(p.url))links.push([p.url,'Page']);
    return '<li><h3>'+esc(p.title)+'</h3><p class="meta">'+where+'</p>'+
      (p.key_idea?'<p class="sum">'+esc(p.key_idea)+'</p>':'')+
      '<div>'+p.topics.map(function(t){return '<span class="badge topic">'+esc(topics[t]||t)+'</span>';}).join('')+
      '<span class="badge">'+esc(String(p.role).toLowerCase())+'</span>'+
      (p.peer_review==='preprint'?'<span class="badge pre">preprint</span>':'')+badge(p)+'</div>'+
      '<p class="links">'+links.map(function(l){return '<a href="'+esc(l[0])+'" rel="noopener" aria-label="'+esc(l[1]+': '+p.title)+'">'+l[1]+'</a>';}).join('')+'</p></li>';
  }
  function state(){var s={};ids.forEach(function(id){s[id]=$(id).value;});return s;}
  function draw(){
    $('rows').innerHTML=current.slice(0,shown).map(item).join('');
    $('count').textContent=current.length+' of '+papers.length+' papers'+(current.length>shown?', '+shown+' shown':'');
    $('more').hidden=current.length<=shown;
  }
  function apply(keepHash){
    var s=state(),q=s.q.trim().toLowerCase();
    current=papers.filter(function(p){
      return (!s.topic||p.topics.indexOf(s.topic)>=0)&&(!s.role||p.role===s.role)&&
        (!s.since||(+p.year||0)>=+s.since)&&
        (!s.ver||(s.ver==='yes')===verified(p))&&
        (!s.oa||(s.oa==='yes')===!!p.oa_pdf)&&
        (!q||(p.title+' '+p.first_author+' '+p.venue+' '+p.key_idea+' '+p.method).toLowerCase().indexOf(q)>=0);
    });
    current.sort(function(a,b){
      if(s.sort==='title')return a.title.localeCompare(b.title);
      var d=(+a.year||0)-(+b.year||0);
      return (s.sort==='old'?d:-d)||a.title.localeCompare(b.title);
    });
    shown=STEP;draw();
    if(!keepHash){
      var h=new URLSearchParams();
      ids.forEach(function(id){if(s[id]&&!(id==='sort'&&s[id]==='new'))h.set(id,s[id]);});
      history.replaceState(null,'',h.toString()?'#'+h.toString():location.pathname+location.search);
    }
  }
  function fromHash(){
    var h=new URLSearchParams(location.hash.slice(1));
    ids.forEach(function(id){
      var v=h.get(id)||(id==='sort'?'new':'');
      if(id==='topic'&&(v==='optic2'||v==='optic3'))v='optic';
      $(id).value=v;
      if($(id).value!==v)$(id).value='';
    });
    apply(true);
  }
  function options(select,pairs){
    pairs.forEach(function(p){var o=document.createElement('option');o.value=p[0];o.textContent=p[1];select.appendChild(o);});
  }
  fetch('data/papers.json').then(function(r){if(!r.ok)throw new Error(r.status);return r.json();}).then(function(d){
    papers=d.papers;topics=d.topics;
    var used={};papers.forEach(function(p){p.topics.forEach(function(t){used[t]=1;});});
    options($('topic'),Object.keys(topics).filter(function(k){return used[k];}).map(function(k){return [k,topics[k]];})
      .sort(function(a,b){return a[1].localeCompare(b[1]);}));
    var roles={};papers.forEach(function(p){roles[p.role]=1;});
    options($('role'),Object.keys(roles).sort().map(function(r){return [r,r.charAt(0)+r.slice(1).toLowerCase()];}));
    var form=$('filters');
    form.addEventListener('input',function(){apply(false);});
    form.addEventListener('change',function(){apply(false);});
    form.addEventListener('submit',function(e){e.preventDefault();});
    form.addEventListener('reset',function(){setTimeout(function(){apply(false);},0);});
    $('more').addEventListener('click',function(){
      var first=shown;shown+=STEP*2;draw();
      var next=$('rows').children[first];
      if(next){next.setAttribute('tabindex','-1');next.focus({preventScroll:true});}
    });
    window.addEventListener('hashchange',fromHash);
    form.hidden=false;fromHash();
  }).catch(function(){$('count').textContent='The paper list could not be loaded. The catalog files are in the repository.';});
})();
"""

DATA_JS = r"""
(function(){
  'use strict';
  var form=document.getElementById('filters'),q=document.getElementById('q'),group=document.getElementById('group');
  var cards=Array.prototype.slice.call(document.querySelectorAll('.data'));
  var sections=Array.prototype.slice.call(document.querySelectorAll('section[data-group]'));
  function apply(){
    var words=q.value.trim().toLowerCase().split(/\s+/).filter(Boolean),n=0;
    cards.forEach(function(c){
      var text=c.textContent.toLowerCase();
      var ok=words.every(function(w){return text.indexOf(w)>=0;})&&(!group.value||c.closest('section').getAttribute('data-group')===group.value);
      c.hidden=!ok;if(ok)n++;
    });
    sections.forEach(function(s){s.hidden=!s.querySelector('.data:not([hidden])');});
    document.getElementById('count').textContent=n+' of '+cards.length+' data sets';
  }
  form.addEventListener('input',apply);
  form.addEventListener('change',apply);
  form.addEventListener('submit',function(e){e.preventDefault();});
  form.addEventListener('reset',function(){setTimeout(apply,0);});
  form.hidden=false;
})();
"""


# ---------------------------------------------------------------- pages
def page(nav, active, title, description, body, built, script=""):
    links = "".join('<li><a href="%s"%s>%s</a></li>' % (href, ' aria-current="page"' if href == active else "", esc(name)) for href, name in nav)
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="color-scheme" content="light">
<title>%s</title>
<meta name="description" content="%s">
<link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap"><a class="brand" href="index.html"><img src="assets/icon.svg" alt="" width="28" height="28">Visual attacks on vehicle cameras</a><nav aria-label="Main"><ul>%s</ul></nav></div></header>
<main id="main">
%s
</main>
<footer><div class="wrap">PhD research by Ilkim Aydar, work in progress. Nothing here is peer reviewed. This site sets no cookies and loads nothing from other sites. Built %s from <a href="%s">the repository</a> (MIT License).</div></footer>
%s</body>
</html>
""" % (esc(title + " | " + SITE_NAME if active != "index.html" else SITE_NAME), esc(description), links, body, esc(built), REPO,
       '<script src="assets/%s"></script>\n' % script if script else "")


def head_block(kicker, title, lead):
    return '<div class="wrap head"><p class="kicker">%s</p><h1>%s</h1><p class="lead">%s</p></div>' % (esc(kicker), esc(title), lead)


def news_items(root):
    return "".join('<li><time datetime="%s">%s</time><span>%s</span></li>'
                   % (day, datetime.date.fromisoformat(day).strftime("%d %b %Y").lstrip("0"), esc(text))
                   for day, text, needs in NEWS if not needs or (root / needs).is_dir())


def index_page(n, svg, table, root):
    stat = [(n["papers"], "papers in the literature map"), (n["verified"], "matched to a Crossref or arXiv record"),
            (n["topics"], "research topics"), (n["records"], "coded records in the mapping study")]
    if n["datasets"]:
        stat.append((n["datasets"], "public data sets described"))
    if n["tools"]:
        stat.append((n["tools"], "reusable tools"))
    cards = [("map", "literature.html", "Literature map", "%d papers on physical visual attacks, defenses and related work. Search by topic, year, role and open access." % n["papers"], "Search the papers")]
    if n["datasets"]:
        cards.append(("data", "data.html", "Data guide", "%d public recordings for light, night and camera-attack research: what was recorded, size, labels, licence and access." % n["datasets"], "Find a data set"))
    if n["tools"]:
        cards.append(("tools", "tools.html", "Tools", "Colab notebooks that carry their code, Word builders, reference formatting and number checks. Python standard library.", "See the tools"))
    cards.append(("study", REPO + "/tree/main/exp/P2_map", "Mapping study", "%d coded records on light-based attacks and defenses for camera perception, with agreement statistics and the analysis script." % n["records"], "Open on GitHub"))
    cards.append(("sim", REPO + "/tree/main/exp/P2_sim", "Simulators", "A perception-level closed-loop simulator without images, a restrict-only supervisor, baselines and result tables. Simulated results only.", "Open on GitHub"))
    card_html = "".join('<li class="card link">%s<h3><a href="%s">%s</a></h3><p>%s</p><p class="go" aria-hidden="true">%s &rarr;</p></li>'
                        % (icon(i), href, esc(name), esc(text), esc(go)) for i, href, name, text, go in cards)
    second = ('<a class="btn" href="data.html">Browse the data guide</a>' if n["datasets"] else '<a class="btn" href="%s">Open the repository</a>' % REPO)
    return """<div class="hero"><div class="wrap hero-grid">
<div>
<p class="kicker">PhD research &middot; work in progress</p>
<h1>%s</h1>
<p class="lead">%s</p>
<div class="actions"><a class="btn primary" href="literature.html">Search the literature map</a>%s</div>
<p class="status">%s</p>
</div>
<figure><img src="assets/hero.svg" width="640" height="440" alt="Drawing: a road bends at night, amber light falls on the guardrail, and a detection box surrounds a traffic sign with an orange sticker."></figure>
</div></div>
<div class="wrap">
<section class="block" aria-labelledby="use"><h2 id="use">What you can use today</h2>
<ul class="cards">%s</ul></section>
<section class="block" aria-labelledby="numbers"><h2 id="numbers">Numbers at a glance</h2>
<ul class="stats">%s</ul>
<p class="small muted">Counted from the files of the repository when this page was built. "Matched" means that title, first author and year agree with the record; it does not mean that a person checked the summary.</p></section>
<section class="block" aria-labelledby="years"><h2 id="years">The literature by year and topic</h2>
<p class="muted">Darker cells hold more papers. Choose a topic name to open its papers.</p>
<div class="scroll chart" tabindex="0" role="region" aria-label="Chart, scrolls sideways on small screens">%s</div>
<details><summary>Show the same numbers as a table</summary><div class="scroll" tabindex="0" role="region" aria-label="Table of numbers">%s</div></details>
<p class="small muted">A paper can have several topics, so rows add up to more than the number of papers. The newest column is incomplete: searches ended at different dates.</p></section>
<section class="block" aria-labelledby="how"><h2 id="how">How the work is done</h2>
<h3>A paper gets into the catalog</h3>
<ol class="steps"><li><b>Search</b>by topic, with the queries logged</li><li><b>Look up</b>the DOI in Crossref or the number in arXiv</li><li><b>Match</b>title, first author and year, by script</li><li><b>Publish</b>with its state: verified or not</li></ol>
<h3>A study is done</h3>
<ol class="steps"><li><b>Idea</b>a question that can be answered</li><li><b>Novelty attack</b>search for work that already did it</li><li><b>Pilot</b>on open data</li><li><b>Frozen plan</b>written before the test</li><li><b>Closed data, once</b>no second try on test data</li><li><b>Independent audits</b>numbers, prior work, blind reading</li><li><b>Release</b>code and results with the paper</li></ol></section>
<section class="block" aria-labelledby="news"><h2 id="news">News</h2>
<ul class="news">%s</ul></section>
</div>""" % (esc(SITE_NAME), esc(QUESTION), second, esc(STATUS), card_html,
             "".join("<li><b>%d</b><span>%s</span></li>" % (value, esc(label)) for value, label in stat), svg, table, news_items(root))


def literature_page(n):
    lead = ('Search and filter the catalog. "Verified" means that title, first author and year match a Crossref or arXiv record. '
            "Summaries are short paraphrases written with AI assistance and are not audited: read the paper before you rely on one.")
    return head_block("Literature map", "%d papers, searchable" % n["papers"], esc(lead)) + """
<div class="wrap">
<form id="filters" class="filters" role="search" aria-label="Filter the papers" hidden>
<label class="wide">Search title, author, venue or summary<input id="q" type="search" autocomplete="off"></label>
<label>Topic<select id="topic"><option value="">All topics</option></select></label>
<label>Role<select id="role"><option value="">All roles</option></select></label>
<label>Published<select id="since"><option value="">Any year</option><option value="2018">2018 or later</option><option value="2020">2020 or later</option><option value="2022">2022 or later</option><option value="2024">2024 or later</option><option value="2026">2026 or later</option></select></label>
<label>Record<select id="ver"><option value="">Verified or not</option><option value="yes">Verified</option><option value="no">Not verified</option></select></label>
<label>Access<select id="oa"><option value="">Any access</option><option value="yes">Open PDF known</option><option value="no">No open PDF known</option></select></label>
<label>Order<select id="sort"><option value="new">Newest first</option><option value="old">Oldest first</option><option value="title">Title A to Z</option></select></label>
<button type="reset">Clear filters</button>
</form>
<p id="count" class="count" role="status">Loading the papers...</p>
<noscript><p class="note">The search needs JavaScript. The same data is in the <a href="%s/tree/main/catalog">catalog CSV files</a>.</p></noscript>
<ol id="rows" class="papers" aria-label="Papers"></ol>
<button id="more" type="button" hidden>Show more papers</button>
</div>""" % REPO


def data_page(rows):
    groups = []
    for row in rows:
        if row["group"] not in groups:
            groups.append(row["group"])
    sections = []
    for i, group in enumerate(groups, 1):
        cards = []
        for row in [r for r in rows if r["group"] == group]:
            name = esc(row["name"])
            if re.match(r"^https?://", row.get("url", "")):
                name = '<a href="%s" rel="noopener">%s</a>' % (esc(row["url"]), name)
            read = "read %s" % row["licence_read"] if re.match(r"^\d{4}-\d\d-\d\d$", row.get("licence_read", "")) else "licence text not read"
            fields = [("Recorded", row["recorded"]), ("Size", row["size"]), ("Labels", row["labels"]), ("Camera", row["camera"]),
                      ("Licence", "%s (%s)" % (row["licence"], read)), ("Access", row["access"]), ("Facts from", row["source"])]
            cards.append('<article class="data" id="%s"><h3>%s</h3><dl>%s</dl></article>'
                         % (esc(row["id"]), name, "".join("<dt>%s</dt><dd>%s</dd>" % (k, esc(v or "unknown")) for k, v in fields)))
        sections.append('<section class="block" data-group="g%d" aria-labelledby="g%d"><h2 id="g%d">%s</h2><div class="datagrid">%s</div></section>'
                        % (i, i, i, esc(group), "".join(cards)))
    options = "".join('<option value="g%d">%s</option>' % (i, esc(g)) for i, g in enumerate(groups, 1))
    lead = "What was recorded, how much of it, with which labels and camera, under which licence, and how to get it. %d data sets." % len(rows)
    return head_block("Data guide", "Public recordings for light, night and camera-attack research", esc(lead)) + """
<div class="wrap">
<p class="note"><b>Read the licence at the source before you use, share or publish anything.</b> The licence entries are short notes of what was found on the date shown, not legal advice. "Unknown" means that no statement was found. Sizes and access can change. Corrections are welcome as <a href="%s/issues/new/choose">issues</a>.</p>
<form id="filters" class="filters" role="search" aria-label="Filter the data sets" hidden>
<label>Search<input id="q" type="search" autocomplete="off"></label>
<label>Group<select id="group"><option value="">All groups</option>%s</select></label>
<button type="reset">Clear filters</button>
</form>
<p id="count" class="count" role="status">%d data sets</p>
<p><a href="data/datasets.csv" download>Download the table as CSV</a></p>
%s
</div>""" % (REPO, options, len(rows), "".join(sections))


def tools_page(files):
    cards = "".join(
        '<article class="card"><span class="tag">%s</span><h3>%s</h3><p>%s</p><pre tabindex="0"><code>%s</code></pre>'
        '<p class="go"><a href="%s/blob/main/tools/%s">Source of %s</a></p></article>'
        % (esc(name), esc(title), esc(text), esc(command), REPO, name, esc(name))
        for name, title, text, command in TOOLS if name in files)
    lead = ("Small scripts from the daily work of this research that others can use. Python standard library only. "
            "Two of them can also use Microsoft Word on Windows, if it is installed.")
    return head_block("Tools", "Scripts you can reuse", esc(lead)) + """
<div class="wrap">
<p>Inputs, outputs and limits of each script are described in <a href="%s/tree/main/tools">tools/README.md</a>. Run the tests with <code>python -m unittest discover -s tools/tests</code>.</p>
<div class="stack">%s</div>
</div>""" % (REPO, cards)


def design_page(papers, counts):
    by_id = {pid: p for p in papers for pid in p["ids"]}
    cards = []
    for d in DESIGNS:
        closest = [by_id[i] for i in CLOSEST.get(d["key"], []) if i in by_id]
        closest_html = ""
        if closest:
            items = "".join('<li>%s <span class="muted small">(%s, %s)</span></li>' % (esc(p["title"]), esc(p["first_author"]), esc(p["year"])) for p in closest)
            closest_html = '<p class="small muted">Close prior work found by the literature pass (not audited):</p><ul class="tight small">%s</ul>' % items
        questions = "".join("<li>%s</li>" % esc(q) for q in d["open"])
        cards.append("""<article class="card" id="%s"><span class="tag">%d. %s</span><h2>%s</h2>
<p>%s</p>
<dl class="kv"><dt>Independent cue</dt><dd>%s</dd><dt>Consistency check</dt><dd>%s</dd><dt>Proposed module</dt><dd>%s</dd><dt>Open questions</dt><dd><ul class="tight">%s</ul></dd></dl>
%s
<p class="limit"><b>Known weak point.</b> %s</p>
<p class="small"><a href="literature.html#topic=%s">%d papers on this cue</a></p></article>""" % (
            d["key"], d["n"], esc(d["name"]), esc(d["title"]), esc(d["idea"]), esc(d["cue"]), esc(d["check"]), esc(d["module"]), questions,
            closest_html, esc(d["limit"]), d["key"], counts.get(d["key"], 0)))
    lead = ("Each design keeps the existing detector unchanged, adds one cheap physical cue, and turns their disagreement into a "
            'calibrated decision that can also say "not enough evidence".')
    return head_block("Research design", "Five consistency checks around an unchanged detector", esc(lead)) + """
<div class="wrap">
<p class="note">Thesis working title: <i>Lightweight and Explainable AI for Detecting Adversarial Attacks on Object Detection in Autonomous Vehicles.</i> The designs below are hypotheses. No result on them is reported on this site.</p>
<ol class="steps"><li><b>Input</b>camera frames, with or without a physical attack</li><li><b>Existing detector</b>unchanged: boxes, labels, confidence</li><li><b>Independent cue</b>shape, shadow, reflection, light or motion</li><li><b>Consistency check</b>do the cue and the detector agree?</li><li><b>Decision</b>flag with region and cue, no alarm, or abstain</li></ol>
<p class="muted">Methods are to be compared at matched false-alarm rates, on held-out recordings, with processing time per frame reported.</p>
<div class="stack">%s</div>
</div>""" % "".join(cards)


def about_page():
    return head_block("About", "Who does this, and how", "Ilkim Aydar, PhD research on the security of camera perception in vehicles. "
                      "This site shows what is ready to use; drafts stay private until they are checked.") + """
<div class="wrap">
<section class="block" aria-labelledby="status"><h2 id="status">Status</h2>
<p class="status">%s</p>
<p>What is published today comes from a literature study and from a simulator that runs under stated assumptions. None of it is a result from a real vehicle.</p></section>
<section class="block" aria-labelledby="entry"><h2 id="entry">How papers enter the literature map</h2>
<ul class="tight">
<li>Candidate papers are found by searches for one topic at a time; the queries are logged.</li>
<li>Each paper is looked up by DOI in Crossref or by number in the arXiv API. It counts as verified only when title, first author and year of that record match. The lookup is logged with its time.</li>
<li>Summaries are short paraphrases, not copied abstracts. No independent person has audited them.</li>
<li>Open-access PDF locations come from OpenAlex and arXiv. No PDF is hosted here.</li>
</ul></section>
<section class="block" aria-labelledby="ai"><h2 id="ai">Use of AI</h2>
<p>The literature search, verification scripts, summaries, notebooks, website, drawings, the coding passes of the mapping study, the simulator, the analysis scripts, the tools and the data guide were produced with assistance from AI models (Anthropic Claude, run through the OpenCode agent tool) under the direction of the project owner. Catalog rows carry a machine-computed verification state; notes and summaries have not been independently audited by a human.</p></section>
<section class="block" aria-labelledby="cite"><h2 id="cite">Licence, citation, contact</h2>
<p>The repository is under the MIT License. Paper titles and bibliographic data belong to their publishers and authors. To cite the repository, use <a href="%s/blob/main/CITATION.cff">CITATION.cff</a>. If you rely on a paper found here, cite that paper.</p>
<p>Questions and corrections: <a href="%s/issues">GitHub issues</a>. The same site is mirrored as a <a href="%s">Hugging Face Space</a>.</p></section>
</div>""" % (esc(STATUS), REPO, REPO, SPACE)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8", newline="\n")


def build(out, labels=None, root=ROOT):
    now = datetime.datetime.now(datetime.timezone.utc)
    built = now.strftime("%Y-%m-%d")
    papers = load_papers(labels, root)
    n = stats(root, papers=papers)
    rows, tools = dataset_rows(root), tool_files(root)
    counts, names = {}, {}
    for p in papers:
        for t in p["topics"]:
            counts[t] = counts.get(t, 0) + 1
    for key, name in TOPICS.values():
        names[key] = name

    write(out / "assets" / "style.css", CSS)
    write(out / "assets" / "icon.svg", ICON)
    write(out / "assets" / "hero.svg", HERO)
    write(out / "assets" / "literature.js", LITERATURE_JS)
    out.mkdir(parents=True, exist_ok=True)
    (out / ".nojekyll").write_bytes(b"")
    public = [{k: p[k] for k in ("id", "topics", "title", "first_author", "venue", "year", "role", "relevance", "key_idea",
                                 "method", "peer_review", "verification", "doi", "arxiv", "url", "oa_pdf")} for p in papers]
    write(out / "data" / "papers.json", json.dumps({"built": built, "topics": names, "papers": public}, ensure_ascii=False, separators=(",", ":")))

    nav = [("index.html", "Home"), ("literature.html", "Literature map")]
    if rows:
        nav.append(("data.html", "Data guide"))
    if tools:
        nav.append(("tools.html", "Tools"))
    nav += [("design.html", "Research design"), ("about.html", "About")]

    svg, table = chart(papers, now.year)
    pages = [("index.html", "Home", "PhD research on physical visual attacks on vehicle cameras: literature map, mapping study, simulators, tools and data guide.",
              index_page(n, svg, table, root), ""),
             ("literature.html", "Literature map", "%d papers on physical visual attacks on camera perception, searchable." % n["papers"],
              literature_page(n), "literature.js"),
             ("design.html", "Research design", "Five consistency checks around an unchanged detector: hypotheses of a PhD plan.",
              design_page(papers, counts), ""),
             ("about.html", "About", "Who does this research and how the material on this site is made.", about_page(), "")]
    if rows:
        write(out / "assets" / "data.js", DATA_JS)
        (out / "data" / "datasets.csv").write_bytes((root / "data-guide" / "datasets.csv").read_bytes())
        pages.append(("data.html", "Data guide", "Public recordings for light, night and camera-attack research, with licences and access.",
                      data_page(rows), "data.js"))
    if tools:
        pages.append(("tools.html", "Tools", "Reusable research scripts: Colab notebooks, Word builders, reference and number checks.",
                      tools_page(tools), ""))
    for name, title, description, body, script in pages:
        write(out / name, page(nav, name, title, description, body, built, script))
    return n


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    labels = None
    if "--labels" in args:
        position = args.index("--labels")
        labels = set(filter(None, args[position + 1].split(","))) if position + 1 < len(args) else set()
        args = args[:position] + args[position + 2:]
    if len(args) != 1:
        print(__doc__)
        return 2
    out = pathlib.Path(args[0]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    n = build(out, labels)
    print("site built: " + ", ".join("%s %d" % (k, v) for k, v in n.items()) + " -> " + str(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())

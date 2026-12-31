#!/usr/bin/env python3
"""Build the static website of this repository.

Usage: python scripts/build_site.py <output_dir> [--labels LIT_A1,LIT_A2,...]

Reads catalog/, work/OA_RESOLVE/, exp/P2_map/coding_final.tsv, data-guide/datasets.csv and tools/. Writes the HTML
pages, assets/, data/ and .nojekyll. Every number on the pages is counted here from those files. A page for the data
guide or the tools is written only when the folder exists. Fonts come from site-assets/; nothing is loaded from other sites. Light design only.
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
STATUS = "Experiments on real recordings are under way; code and results are released together with each paper."
SITE_NAME = "Computer Vision for Autonomous Vehicles"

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
    "LIT_IEEE": ("ieee", "Found in IEEE Xplore"),
    "EMBED_1": ("embedded", "Vehicle computing platforms and latency budgets"),
    "LIT_OPT": ("optic", "Light and optic attacks"),
    "LIT_OPT2": ("optic", "Light and optic attacks"),
    "LIT_OPT3": ("optic", "Light and optic attacks"),
}

PASSES = {"ieee", "background"}  # search passes, not topics
VERIFIED = ("VERIFIED", "ARXIV_API_VERIFIED")

# Rows of the table by topic and year: (family, [(topic key, short label)])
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
    ("Other search passes", [("ieee", "Found in IEEE Xplore"), ("background", "Background sources")]),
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

QUESTION = ("Self-driving cars rely on cameras, and cameras are least reliable when the light is difficult: at night, in glare, with "
            "reflections and shadows. This PhD research asks what vision models can still read from such scenes, how light can mislead "
            "them, and how a vehicle can tell when not to trust its camera.")

PLAN_QUESTIONS = [
    "What can a camera still tell about the road when headlights, reflections and darkness dominate the picture?",
    "Which natural and forged light makes detectors fail, and can a cheap second look notice it?",
    "How should a vehicle decide that the evidence from its camera is not enough?",
]

SIMULATION = [
    'The simulation work of 2027 uses <a href="https://carla.org">CARLA</a>, an open-source driving simulator. Version 1.0 '
    "(November 2026) runs on Unreal Engine 5.8. Street lamps, headlights, rain, wet roads and camera properties can be set for "
    "each scene, so a night scene can be repeated with one thing changed.",
]
SIMULATION_STEPS = [
    "Set-up and speed test: a small town, one front camera, 1920 x 1080.",
    "Two cameras on the vehicle, front and right, on two graphics cards.",
    "Night scenes at 30 to 40 mph: lamps, wet and dry road, other vehicles with and without lights.",
    "Comparison with real night recordings, because a simulator alone proves little.",
    "Release of scene lists, settings and code together with the papers.",
]
METHOD = [
    "Write down a question that can be answered.",
    "Search for work that already answered it, and drop the idea if it exists.",
    "Try it on open development data.",
    "Freeze the analysis plan before the test data are opened.",
    "Use the test data once.",
    "Have numbers, prior work and text checked by independent readers.",
    "Release code and results with the paper.",
]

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
    ("2026-12-31", "Simulation in CARLA added to the plan. New design of this site.", ""),
    ("2026-12-30", "Guide to public data sets for light and night driving. Reusable tools with tests.", "data-guide"),
    ("2026-12-10", "Mapping study of attacks with light: coding tables and analysis script.", ""),
    ("2026-11-28", "48 peer-reviewed papers on attacks with light, defences and harmless look-alikes.", ""),
    ("2026-11-19", "First public version.", ""),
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


# ---------------------------------------------------------------- numbers by topic and year
def year_buckets(papers, this_year):
    years = [int(p["year"]) for p in papers if str(p["year"]).isdigit()]
    last = min(max(years), this_year) if years else this_year
    first = last - 6
    names = ["to %d" % (first - 1)] + [str(y) for y in range(first, last)] + ["%d+" % last]

    def index(year):
        return 0 if year < first else min(year, last) - first + 1

    return names, index


def year_table(papers, this_year):
    names, index = year_buckets(papers, this_year)
    per_year, cells = [0] * len(names), {}
    for p in papers:
        if not str(p["year"]).isdigit():
            continue
        c = index(int(p["year"]))
        per_year[c] += 1
        for t in p["topics"]:
            cells.setdefault(t, [0] * len(names))[c] += 1
    head = "".join('<th scope="col">%s</th>' % esc(n) for n in names)
    body = "".join('<tr><th scope="row"><a href="#topic=%s">%s</a></th>%s<td>%d</td></tr>'
                   % (key, esc(label), "".join("<td>%s</td>" % (v or "") for v in cells[key]), sum(cells[key]))
                   for _, rows in FAMILIES for key, label in rows if key in cells)
    body += '<tr><th scope="row">All papers, each counted once</th>%s<td>%d</td></tr>' % ("".join("<td>%d</td>" % v for v in per_year), sum(per_year))
    return ('<table class="numbers"><thead><tr><th scope="col">Topic</th>%s<th scope="col">All</th></tr></thead><tbody>%s</tbody></table>' % (head, body))


# ---------------------------------------------------------------- style and scripts
ICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><circle cx="16" cy="16" r="14" fill="#14171c"/><circle cx="16" cy="16" r="5" fill="#fff"/></svg>
"""

CSS = """
@font-face{font-family:"Plex";font-weight:400;font-display:swap;src:url(IBMPlexSans-Regular-Latin1.woff2) format("woff2")}
@font-face{font-family:"Plex";font-weight:500;font-display:swap;src:url(IBMPlexSans-Medium-Latin1.woff2) format("woff2")}
@font-face{font-family:"Plex";font-weight:600;font-display:swap;src:url(IBMPlexSans-SemiBold-Latin1.woff2) format("woff2")}
@font-face{font-family:"Plex Extended";font-weight:400;font-display:swap;src:url(IBMPlexSans-Regular-Latin2.woff2) format("woff2")}
@font-face{font-family:"Plex Extended";font-weight:500;font-display:swap;src:url(IBMPlexSans-Medium-Latin2.woff2) format("woff2")}
@font-face{font-family:"Plex Extended";font-weight:600;font-display:swap;src:url(IBMPlexSans-SemiBold-Latin2.woff2) format("woff2")}
:root{--ink:#14171c;--soft:#59616b;--line:#dfe2e6;--field:#a9b0b9;--link:#0b4a8f;--label:13rem;--side:9.5rem}
*{box-sizing:border-box}
html{color-scheme:light;-webkit-text-size-adjust:100%}
body{margin:0;background:#fff;color:var(--ink);font:400 1.0625rem/1.6 "Plex","Plex Extended",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;font-kerning:normal}
.wrap{max-width:68rem;margin:0 auto;padding:0 2rem}
a{color:var(--link);text-decoration-thickness:1px;text-underline-offset:.2em}
a:hover{text-decoration-thickness:2px}
:focus-visible{outline:2px solid var(--link);outline-offset:3px}
.skip{position:absolute;left:-9999px}
.skip:focus{left:1rem;top:1rem;z-index:2;background:#fff;padding:.4rem .8rem}
header .wrap{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:.35rem 2rem;padding-top:1.4rem;padding-bottom:1.4rem}
header a{color:var(--soft);text-decoration:none}
header a:hover{color:var(--ink)}
header .name{color:var(--ink);font-weight:600}
nav ul{display:flex;flex-wrap:wrap;gap:.25rem 1.6rem;list-style:none;margin:0;padding:0;font-size:.97rem}
nav a[aria-current]{color:var(--ink);text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:.45em}
main{display:block;min-height:70vh}
.intro{padding:4.5rem 0 4rem}
h1{margin:0;max-width:17em;font-size:clamp(2rem,4.6vw,2.9rem);line-height:1.12;font-weight:500;letter-spacing:-.021em;text-wrap:balance}
.lead{margin:1.5rem 0 0;max-width:39rem;font-size:1.19rem;line-height:1.56;text-wrap:pretty}
.band{display:grid;grid-template-columns:var(--label) minmax(0,1fr);column-gap:2rem;border-top:1px solid var(--ink);padding:1.15rem 0 4rem}
.band>h2{position:sticky;top:1.15rem;align-self:start;margin:0;font-size:1.0625rem;line-height:1.5;font-weight:600}
#find>h2{position:static}
.band>.body{min-width:0}
.body>p,.body>ol.text{max-width:41rem}
p{margin:0 0 1rem;text-wrap:pretty}
.body>:last-child{margin-bottom:0}
ol.text{margin:0 0 1rem;padding-left:1.35rem}
ol.text li{margin:0 0 .5rem;padding-left:.25rem}
.row{display:grid;grid-template-columns:minmax(0,1fr) var(--side);column-gap:2rem;padding:1.15rem 0;border-top:1px solid var(--line)}
.row:first-child{border-top:0;padding-top:0}
.row:last-child{padding-bottom:0}
.row.full{grid-template-columns:minmax(0,1fr)}
.row h3{margin:0 0 .2rem;font-size:1.0625rem;line-height:1.45;font-weight:500;text-wrap:pretty}
.row h3 a{color:var(--ink);text-decoration-color:var(--field)}
.row h3 a:hover{color:var(--link);text-decoration-color:currentColor;text-decoration-thickness:1px}
#rows h3 a:not(:hover){text-decoration:none}
.row p{margin:0 0 .3rem;max-width:41rem}
.soft,.side{color:var(--soft)}
.small,.side{font-size:.94rem;line-height:1.55}
.side a{margin-right:.8rem;white-space:nowrap}
.items{list-style:none;margin:0;padding:0}
.log{display:grid;grid-template-columns:var(--side) minmax(0,1fr);gap:.55rem 2rem;margin:0}
.log dt{color:var(--soft);font-variant-numeric:tabular-nums}
.log dd{margin:0}
dl.facts{display:grid;grid-template-columns:5.5rem minmax(0,1fr);gap:.2rem 1rem;margin:.55rem 0 0;font-size:.94rem;line-height:1.5}
dl.facts dt{color:var(--soft)}
dl.facts dd{margin:0;overflow-wrap:anywhere}
details{margin:.55rem 0 0;font-size:.94rem}
summary{color:var(--soft);cursor:pointer}
summary:hover{color:var(--ink)}
details ul{margin:.4rem 0 0;padding-left:1.2rem}
form .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(9.5rem,1fr));gap:.9rem 1.25rem}
form .grid+.grid{margin-top:.9rem}
label{display:block;color:var(--soft);font-size:.9rem}
input,select{display:block;width:100%;height:2.6rem;margin-top:.25rem;padding:0 .6rem;font:inherit;font-size:1rem;color:var(--ink);background-color:#fff;border:1px solid var(--field);border-radius:2px}
input:hover,select:hover{border-color:var(--ink)}
button{padding:0;font:inherit;color:var(--link);background:none;border:0;cursor:pointer;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:.2em}
button:hover{text-decoration-thickness:2px}
.count{display:flex;gap:1.4rem;margin:1.15rem 0 0;color:var(--soft)}
#rows .band:not(:last-child){padding-bottom:2.5rem}
.wide{overflow-x:auto}
table.numbers{border-collapse:collapse;width:100%;min-width:40rem;font-size:.9rem;font-variant-numeric:tabular-nums}
.numbers th,.numbers td{padding:.4rem .4rem;border-top:1px solid var(--line);text-align:right;font-weight:400;white-space:nowrap}
.numbers thead th{border-top:0;padding-top:0;color:var(--soft)}
.numbers th:first-child{padding-left:0;text-align:left}
.numbers td:last-child,.numbers th:last-child{padding-right:0}
.numbers a{color:var(--ink);text-decoration:none}
.numbers a:hover{color:var(--link);text-decoration:underline}
pre{margin:.55rem 0 0;padding:.75rem .9rem;white-space:pre-wrap;overflow-wrap:anywhere;background:#f5f6f7;font-size:.86rem;line-height:1.55}
code{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace;font-size:.95em}
pre code{font-size:1em}
[hidden]{display:none!important}
footer{border-top:1px solid var(--line);color:var(--soft);font-size:.92rem}
footer .wrap{display:grid;grid-template-columns:var(--label) minmax(0,1fr);column-gap:2rem;padding-top:1.4rem;padding-bottom:3.5rem}
footer p{margin:0;max-width:41rem}
footer a{color:inherit}
@media (max-width:52rem){
.wrap{padding:0 1.25rem}
header .wrap{padding-top:1.1rem;padding-bottom:1.1rem}
nav ul{gap:.1rem 1.05rem}
.intro{padding:2.75rem 0 2.75rem}
.lead{font-size:1.1rem}
.band{display:block;padding:1rem 0 2.75rem}
.band>h2{position:static;margin-bottom:.9rem}
.row{display:block}
.side{margin-top:.15rem}
footer .wrap{display:block}
}
@media (max-width:34rem){.log{display:block}.log dd{margin-bottom:.8rem}}
@media print{header nav,form,button{display:none}.band>h2{position:static}}
"""

LITERATURE_JS = r"""
(function(){
  'use strict';
  var STEP=40;
  var papers=[],topics={},shown=STEP,current=[];
  var ids=['q','topic','role','since','oa'];
  var $=function(id){return document.getElementById(id);};
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function web(u){return /^https?:\/\//i.test(u||'')?u:'';}
  function verified(p){return p.verification==='VERIFIED'||p.verification==='ARXIV_API_VERIFIED';}
  function item(p){
    var links=[];
    if(p.doi)links.push(['https://doi.org/'+p.doi,'DOI']);
    if(p.arxiv)links.push(['https://arxiv.org/abs/'+p.arxiv,'arXiv']);
    if(web(p.oa_pdf))links.push([p.oa_pdf,'PDF']);
    if(!links.length&&web(p.url))links.push([p.url,'Page']);
    var facts=p.topics.filter(function(t){return t!=='ieee'&&t!=='background';}).map(function(t){return topics[t]||t;});
    facts.push(String(p.role).toLowerCase());
    if(p.peer_review==='preprint')facts.push('preprint');
    if(!verified(p))facts.push('record not verified');
    return '<li class="row"><div><h3>'+(links.length?'<a href="'+esc(links[0][0])+'" rel="noopener">'+esc(p.title)+'</a>':esc(p.title))+'</h3>'+
      '<p class="soft small">'+[p.first_author,p.venue].filter(Boolean).map(esc).join(', ')+'</p>'+
      (p.key_idea?'<p class="small">'+esc(p.key_idea)+'</p>':'')+
      '<p class="soft small">'+facts.map(esc).join('; ')+'</p></div>'+
      '<div class="side">'+links.map(function(l){return '<a href="'+esc(l[0])+'" rel="noopener" aria-label="'+esc(l[1]+': '+p.title)+'">'+l[1]+'</a>';}).join(' ')+'</div></li>';
  }
  function state(){var s={};ids.forEach(function(id){s[id]=$(id).value;});return s;}
  function draw(){
    var html='',year=null;
    current.slice(0,shown).forEach(function(p){
      if(p.year!==year){html+=(year===null?'':'</ol></section>')+'<section class="band"><h2>'+esc(p.year||'No year')+'</h2><ol class="items">';year=p.year;}
      html+=item(p);
    });
    $('rows').innerHTML=html+(year===null?'':'</ol></section>');
    $('count').textContent=(current.length===papers.length?'':current.length+' of ')+papers.length+' papers';
    $('more').hidden=current.length<=shown;
  }
  function apply(keepHash){
    var s=state(),q=s.q.trim().toLowerCase();
    current=papers.filter(function(p){
      return (!s.topic||p.topics.indexOf(s.topic)>=0)&&(!s.role||p.role===s.role)&&
        (!s.since||(+p.year||0)>=+s.since)&&(!s.oa||!!p.oa_pdf)&&
        (!q||(p.title+' '+p.first_author+' '+p.venue+' '+p.key_idea+' '+p.method).toLowerCase().indexOf(q)>=0);
    });
    shown=STEP;draw();
    $('clear').hidden=!ids.some(function(id){return s[id];});
    if(!keepHash){
      var h=new URLSearchParams();
      ids.forEach(function(id){if(s[id])h.set(id,s[id]);});
      history.replaceState(null,'',h.toString()?'#'+h.toString():location.pathname+location.search);
    }
  }
  function fromHash(){
    var h=new URLSearchParams(location.hash.slice(1));
    ids.forEach(function(id){
      var v=h.get(id)||'';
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
    papers.sort(function(a,b){return (+b.year||0)-(+a.year||0)||a.title.localeCompare(b.title);});
    var used={};papers.forEach(function(p){p.topics.forEach(function(t){used[t]=1;});});
    options($('topic'),Object.keys(topics).filter(function(k){return used[k];}).map(function(k){return [k,topics[k]];})
      .sort(function(a,b){return a[1].localeCompare(b[1]);}));
    var roles={};papers.forEach(function(p){roles[p.role]=1;});
    options($('role'),Object.keys(roles).sort().map(function(r){return [r,r.charAt(0)+r.slice(1).toLowerCase()];}));
    var form=$('filters');
    form.addEventListener('input',function(){apply(false);});
    form.addEventListener('change',function(){apply(false);});
    form.addEventListener('submit',function(e){e.preventDefault();});
    $('clear').addEventListener('click',function(){form.reset();apply(false);$('q').focus();});
    $('more').addEventListener('click',function(){
      var first=shown;shown+=STEP*2;draw();
      var next=$('rows').querySelectorAll('.row')[first];
      if(next){next.setAttribute('tabindex','-1');next.focus({preventScroll:true});}
    });
    window.addEventListener('hashchange',function(){fromHash();$('find').scrollIntoView();});
    form.hidden=false;fromHash();
  }).catch(function(){$('count').textContent='The paper list could not be loaded. The catalog files are in the repository.';});
})();
"""

DATA_JS = r"""
(function(){
  'use strict';
  var form=document.getElementById('filters'),q=document.getElementById('q'),group=document.getElementById('group'),clear=document.getElementById('clear');
  var items=Array.prototype.slice.call(document.querySelectorAll('article.row'));
  var sections=Array.prototype.slice.call(document.querySelectorAll('section[data-group]'));
  function apply(){
    var words=q.value.trim().toLowerCase().split(/\s+/).filter(Boolean),n=0;
    items.forEach(function(c){
      var text=c.textContent.toLowerCase();
      var ok=words.every(function(w){return text.indexOf(w)>=0;})&&(!group.value||c.closest('section').getAttribute('data-group')===group.value);
      c.hidden=!ok;if(ok)n++;
    });
    sections.forEach(function(s){s.hidden=!s.querySelector('article.row:not([hidden])');});
    document.getElementById('count').textContent=(n===items.length?'':n+' of ')+items.length+' data sets';
    clear.hidden=!q.value&&!group.value;
  }
  form.addEventListener('input',apply);
  form.addEventListener('change',apply);
  form.addEventListener('submit',function(e){e.preventDefault();});
  clear.addEventListener('click',function(){form.reset();apply();q.focus();});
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
<header><div class="wrap"><a class="name" href="index.html">Ilkim Aydar</a><nav aria-label="Main"><ul>%s</ul></nav></div></header>
<main id="main" class="wrap">
%s
</main>
<footer><div class="wrap"><p>%s</p><p>Work in progress, not peer reviewed. Built from <a href="%s">the repository</a> under the MIT License. No cookies, no trackers.</p></div></footer>
%s</body>
</html>
""" % (esc(title + " - " + SITE_NAME if active != "index.html" else SITE_NAME + " - Ilkim Aydar"), esc(description), links, body, long_date(built), REPO,
       '<script src="assets/%s"></script>\n' % script if script else "")


def long_date(day):
    d = datetime.date.fromisoformat(day)
    return "%d %s %d" % (d.day, d.strftime("%B"), d.year)


def intro(title, *paragraphs):
    return '<div class="intro"><h1>%s</h1>%s</div>\n' % (esc(title), "".join('<p class="lead">%s</p>' % p for p in paragraphs))


def band(name, body, key="", extra=""):
    return '<section class="band"%s%s><h2>%s</h2><div class="body">%s</div></section>\n' % (' id="%s"' % key if key else "", extra, esc(name), body)


def row(title, text, side="", href=""):
    name = '<a href="%s">%s</a>' % (href, esc(title)) if href else esc(title)
    return '<div class="row"><div><h3>%s</h3><p>%s</p></div><div class="side">%s</div></div>' % (name, text, esc(side))


def index_page(n, root):
    projects = [
        row("Night driving on real recordings", "How well cameras and vision models read the road after dark, tested on public recordings. "
            "Code and results are released together with each paper.", "Running"),
        row("Simulation in CARLA", "Night scenes in a small town in which one thing is changed at a time, seen by a front camera and a right camera.",
            "In preparation", "design.html#simulation"),
        row("Attacks with light", "A mapping study of %d coded records on projected light, lasers, reflections and shadows, and on the defences against them."
            % n["records"], "Published 2026", REPO + "/tree/main/exp/P2_map"),
        row("When should a car slow down?", "A closed-loop model, without images, of a supervisor that can only make a car more careful when its camera may be deceived.",
            "Published 2026", REPO + "/tree/main/exp/P2_sim"),
    ]
    resources = [row("Papers", "Attacks against vehicle cameras, defences, and vision at night. Search by topic, kind, year and access.",
                     "%d papers" % n["papers"], "literature.html")]
    if n["datasets"]:
        resources.append(row("Data sets", "Public recordings of night driving, glare, traffic signs and light attacks, with labels, licence and access.",
                             "%d data sets" % n["datasets"], "data.html"))
    if n["tools"]:
        resources.append(row("Tools", "Scripts for notebooks, Word papers, references and number checks, with tests.", "%d scripts" % n["tools"], "tools.html"))
    news = "".join('<dt><time datetime="%s">%s</time></dt><dd>%s</dd>' % (day, long_date(day), esc(text))
                   for day, text, needs in NEWS if not needs or (root / needs).is_dir())
    return (intro(SITE_NAME, esc(QUESTION)) + band("Projects", "".join(projects), "projects") + band("Resources", "".join(resources), "resources")
            + band("News", '<dl class="log">%s</dl>' % news, "news")
            + band("Contact", '<p>Questions and corrections are welcome as <a href="%s/issues">GitHub issues</a>. Code and data tables are in <a href="%s">the repository</a>.</p>'
                   % (REPO, REPO), "contact"))


def literature_page(n, table):
    form = """<form id="filters" role="search" aria-label="Filter the papers" hidden>
<div class="grid"><label>Title, author, venue or summary<input id="q" type="search" autocomplete="off"></label></div>
<div class="grid">
<label>Topic<select id="topic"><option value="">All</option></select></label>
<label>Kind<select id="role"><option value="">All</option></select></label>
<label>Year<select id="since"><option value="">All</option><option value="2018">from 2018</option><option value="2020">from 2020</option><option value="2022">from 2022</option><option value="2024">from 2024</option><option value="2026">from 2026</option></select></label>
<label>Access<select id="oa"><option value="">All</option><option value="yes">open PDF known</option></select></label>
</div>
</form>
<div class="count"><span id="count" role="status">Loading the papers.</span><button id="clear" type="button" hidden>Clear</button></div>
<noscript><p>The search needs JavaScript. The same data is in the <a href="%s/tree/main/catalog">catalog files</a>.</p></noscript>""" % REPO
    return (intro("Papers", "%d papers on attacks against vehicle cameras, on defences and on vision at night. For %d of them, title, first author and year match a "
                  "Crossref or arXiv record. The summaries are short paraphrases written with AI assistance and are not audited: read the paper before you rely on one."
                  % (n["papers"], n["verified"]))
            + band("Search", form, "find") + '<div id="rows"></div>\n<div class="band"><h2>More</h2><div class="body"><p><button id="more" type="button" hidden>Show more papers</button></p>'
            '<p class="soft small">Papers by topic and year. A paper can belong to several topics. The last column of years is incomplete, because the searches ended at different dates.</p>'
            '<div class="wide" tabindex="0" role="region" aria-label="Table, scrolls sideways on small screens">%s</div></div></div>' % table)


def sentence(text):
    text = (text or "unknown").strip()
    return text if text.endswith((".", "?", "!")) else text + "."


def data_page(data):
    groups = []
    for r in data:
        if r["group"] not in groups:
            groups.append(r["group"])
    sections = []
    for i, group in enumerate(groups, 1):
        items = []
        for r in [x for x in data if x["group"] == group]:
            name = esc(r["name"])
            if re.match(r"^https?://", r.get("url", "")):
                name = '<a href="%s" rel="noopener">%s</a>' % (esc(r["url"]), name)
            read = "read %s" % long_date(r["licence_read"]) if re.match(r"^\d{4}-\d\d-\d\d$", r.get("licence_read", "")) else "text not read"
            facts = [("Size", r["size"]), ("Licence", "%s (%s)" % (r["licence"], read)), ("Access", r["access"])]
            more = [("Labels", r["labels"]), ("Camera", r["camera"]), ("Source", r["source"])]
            cells = lambda pairs: "".join("<dt>%s</dt><dd>%s</dd>" % (k, esc(v or "unknown")) for k, v in pairs)
            items.append('<article class="row full" id="%s"><div><h3>%s</h3><p>%s</p><dl class="facts">%s</dl>'
                         '<details><summary>Labels, camera, source</summary><dl class="facts">%s</dl></details></div></article>'
                         % (esc(r["id"]), name, esc(sentence(r["recorded"])), cells(facts), cells(more)))
        sections.append(band(group, "".join(items), "", ' data-group="g%d"' % i))
    options = "".join('<option value="g%d">%s</option>' % (i, esc(g)) for i, g in enumerate(groups, 1))
    form = """<form id="filters" role="search" aria-label="Filter the data sets" hidden>
<div class="grid">
<label>Name, content, licence<input id="q" type="search" autocomplete="off"></label>
<label>Group<select id="group"><option value="">All</option>%s</select></label>
</div>
</form>
<div class="count"><span id="count" role="status">%d data sets</span><button id="clear" type="button" hidden>Clear</button></div>""" % (options, len(data))
    return (intro("Data sets", '%d public recordings for research on light, night driving and camera attacks. The licence entries are short notes of what was found on the date shown, '
                  "not legal advice: read the licence at the source before you use, share or publish anything." % len(data))
            + band("Search", form, "find") + "".join(sections)
            + band("Table", '<p><a href="data/datasets.csv" download>Download the table as CSV</a> or <a href="%s/issues/new/choose">report a correction</a>. "Unknown" means that no statement was found.</p>' % REPO))


TOOL_GROUPS = [("Notebooks", ["bundle_nb.py", "run_nb.py"]), ("Documents", ["md_to_docx.py", "make_conf_paper.py"]),
               ("Checks", ["make_refs.py", "number_gate.py", "abstract_vs_tables.py"])]


def tools_page(files):
    about = {name: (text, command) for name, _, text, command in TOOLS}
    out = []
    for group, names in TOOL_GROUPS:
        items = "".join('<article class="row full"><div><h3><a href="%s/blob/main/tools/%s">%s</a></h3><p>%s</p><pre tabindex="0"><code>%s</code></pre></div></article>'
                        % (REPO, name, esc(name), esc(about[name][0]), esc(about[name][1])) for name in names if name in files)
        if items:
            out.append(band(group, items))
    return (intro("Tools", "Small scripts from the daily work of this research. They need only the Python standard library; two of them can also use Microsoft Word on Windows.")
            + "".join(out) + band("Use", '<p>Inputs, outputs and limits are described in <a href="%s/tree/main/tools">the tools folder</a>. The tests run with '
                                  "<code>python -m unittest discover -s tools/tests</code>.</p>" % REPO))


def design_page(papers, counts):
    by_id = {pid: p for p in papers for pid in p["ids"]}
    items = []
    for d in DESIGNS:
        closest = [by_id[i] for i in CLOSEST.get(d["key"], []) if i in by_id]
        near = ""
        if closest:
            near = '<details><summary>Close prior work</summary><ul>%s</ul></details>' % "".join(
                "<li>%s (%s, %s)</li>" % (esc(p["title"]), esc(p["first_author"]), esc(p["year"])) for p in closest)
        items.append('<article class="row" id="%s"><div><h3>%s</h3><p>%s</p><dl class="facts"><dt>Cue</dt><dd>%s</dd><dt>Check</dt><dd>%s</dd>'
                     '<dt>Question</dt><dd>%s</dd><dt>Weakness</dt><dd>%s</dd></dl>%s</div><div class="side"><a href="literature.html#topic=%s">%d papers</a></div></article>'
                     % (d["key"], esc(d["name"]), esc(d["idea"]), esc(d["cue"]), esc(d["check"]), esc(" ".join(d["open"])), esc(d["limit"]), near, d["key"], counts.get(d["key"], 0)))
    steps = lambda lines: '<ol class="text">%s</ol>' % "".join("<li>%s</li>" % esc(s) for s in lines)
    return (intro("Research plan", "What this research asks, how a study is done, and what comes next.")
            + band("Questions", steps(PLAN_QUESTIONS), "questions")
            + band("Simulation in CARLA", "".join("<p>%s</p>" % p for p in SIMULATION) + steps(SIMULATION_STEPS) + "<p>State: in preparation. No simulation result exists yet.</p>", "simulation")
            + band("How a study is done", steps(METHOD), "method")
            + band("Five checks around an unchanged detector", '<div class="row full"><p>Each idea leaves the detector as it is, adds one cheap physical cue and turns a disagreement into a decision that '
                   'can also be "not enough evidence". These are hypotheses. No result on them is reported here.</p></div>' + "".join(items), "checks"))


def about_page():
    return (intro("About", "This is the PhD research of Ilkim Aydar on computer vision for autonomous vehicles. The site shows what is ready to use. Drafts stay private until they are checked.")
            + band("Status", "<p>%s</p><p>What is published today comes from a literature study and from a model that runs under stated assumptions. None of it is a result from a real vehicle, "
                   "and nothing here is peer reviewed.</p>" % esc(STATUS), "status")
            + band("How a paper enters the list", "<p>Papers are found by searches for one topic at a time, and the queries are logged. Each paper is looked up by DOI in Crossref or by number in arXiv. "
                   "It counts as verified only when title, first author and year match.</p><p>Locations of open PDFs come from OpenAlex and arXiv. No PDF is hosted here.</p>", "entry")
            + band("Use of AI", "<p>The literature search, verification scripts, summaries, notebooks, website, the coding passes of the mapping study, the supervisor model, the analysis scripts, the tools and "
                   "the data guide were produced with assistance from AI models (Anthropic Claude, run through the OpenCode agent tool) under the direction of the project owner.</p>"
                   "<p>Catalog rows carry a machine-computed verification state. Notes and summaries have not been audited by an independent person.</p>", "ai")
            + band("Licence and citation", '<p>The repository is under the MIT License. Titles and bibliographic data belong to their publishers and authors. To cite the repository, use '
                   '<a href="%s/blob/main/CITATION.cff">CITATION.cff</a>. If you rely on a paper found here, cite that paper.</p><p>The typeface is IBM Plex Sans, under the SIL Open Font License.</p>' % REPO, "cite")
            + band("Contact", '<p>Questions and corrections are welcome as <a href="%s/issues">GitHub issues</a>.</p>' % REPO, "contact"))


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8", newline="\n")


def build(out, labels=None, root=ROOT):
    now = datetime.datetime.now(datetime.timezone.utc)
    built = now.strftime("%Y-%m-%d")
    papers = load_papers(labels, root)
    n = stats(root, papers=papers)
    data, tools = dataset_rows(root), tool_files(root)
    counts, names = {}, {}
    for p in papers:
        for t in p["topics"]:
            counts[t] = counts.get(t, 0) + 1
    for key, name in TOPICS.values():
        names[key] = name

    write(out / "assets" / "style.css", CSS)
    write(out / "assets" / "icon.svg", ICON)
    write(out / "assets" / "literature.js", LITERATURE_JS)
    for font in sorted((root / "site-assets").glob("*")) if (root / "site-assets").is_dir() else []:
        (out / "assets" / font.name).write_bytes(font.read_bytes())
    (out / ".nojekyll").write_bytes(b"")
    public = [{k: p[k] for k in ("id", "topics", "title", "first_author", "venue", "year", "role", "relevance", "key_idea",
                                 "method", "peer_review", "verification", "doi", "arxiv", "url", "oa_pdf")} for p in papers]
    write(out / "data" / "papers.json", json.dumps({"built": built, "topics": names, "papers": public}, ensure_ascii=False, separators=(",", ":")))

    nav = [("index.html", "Research"), ("literature.html", "Papers")]
    if data:
        nav.append(("data.html", "Data"))
    if tools:
        nav.append(("tools.html", "Tools"))
    nav += [("design.html", "Plan"), ("about.html", "About")]

    pages = [("index.html", "Research", "PhD research by Ilkim Aydar on computer vision for autonomous vehicles: driving at night, misleading light, simulation in CARLA.",
              index_page(n, root), ""),
             ("literature.html", "Papers", "%d papers on attacks against vehicle cameras, defences and vision at night, searchable." % n["papers"],
              literature_page(n, year_table(papers, now.year)), "literature.js"),
             ("design.html", "Research plan", "Questions, simulation plan and method of a PhD project on computer vision for autonomous vehicles.",
              design_page(papers, counts), ""),
             ("about.html", "About", "Who does this research and how the material on this site is made.", about_page(), "")]
    if data:
        write(out / "assets" / "data.js", DATA_JS)
        (out / "data" / "datasets.csv").write_bytes((root / "data-guide" / "datasets.csv").read_bytes())
        pages.append(("data.html", "Data sets", "Public recordings for light, night and camera-attack research, with licences and access.",
                      data_page(data), "data.js"))
    if tools:
        pages.append(("tools.html", "Tools", "Reusable research scripts: Colab notebooks, Word papers, references and number checks.",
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

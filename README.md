# Computer Vision for Autonomous Vehicles

PhD research by Ilkim Aydar. Website: [ilkimaydar.github.io/phdthesisproject](https://ilkimaydar.github.io/phdthesisproject/)

Self-driving cars rely on cameras, and cameras are least reliable when the light is difficult: at night, in glare, with reflections and shadows. This research asks what vision models can still read from such scenes, how light can mislead them, and how a vehicle can tell when not to trust its camera.

## Current work

- **Night driving on real recordings.** Experiments on real recordings are under way; code and results are released together with each paper.
- **Simulation in CARLA.** In preparation for 2027: controlled night scenes in a small town, seen by a front camera and a right camera at 1920 x 1080. No results yet. See the [plan](https://ilkimaydar.github.io/phdthesisproject/design.html#simulation).
- **Attacks with light.** What is known about light that misleads cameras: the paper list and the mapping study below.

## Published here

| What | Content | Where |
|---|---|---|
| Papers | 685 papers on attacks against vehicle cameras, defences and vision at night; 679 match a Crossref or arXiv record | [search](https://ilkimaydar.github.io/phdthesisproject/literature.html), [`catalog/`](catalog/) |
| Data sets | 32 public recordings with size, labels, licence and access | [search](https://ilkimaydar.github.io/phdthesisproject/data.html), [`data-guide/`](data-guide/) |
| Mapping study | 142 coded records on attacks with light and defences, agreement statistics, analysis script | [`exp/P2_map/`](exp/P2_map/) |
| Supervisor model | Closed-loop model without images: when should a vehicle slow down because its camera may be deceived; baselines and result tables | [`P2_sim/`](exp/P2_sim/), [`P2_sim3/`](exp/P2_sim3/), [`P2_sim4/`](exp/P2_sim4/) |
| Tools | 7 scripts for notebooks, papers, references and number checks, with tests | [`tools/`](tools/) |

Counted from the files on 2026-12-31. A match means that title, first author and year agree with the record; it does not mean that a person checked the summary. Nothing here is peer reviewed, and nothing here is a result from a real vehicle.

## Use

Python 3.10 or newer, standard library only.

```bash
git clone https://github.com/ilkimaydar/phdthesisproject.git
cd phdthesisproject
python scripts/build_site.py site        # rebuild the website from the catalogs
python exp/P2_map/analyze.py exp/P2_map/coding_final.jsonl --agreement exp/P2_map/agreement.json   # recompute the mapping study
python -m unittest discover -s tools/tests   # test the tools
```

## Folders

| Path | What it is |
|---|---|
| `catalog/` | Literature catalogs, one CSV per search task; columns and states in [catalog/README.md](catalog/README.md) |
| `notes/` | Notes per search task: problem map, closest prior work, gaps. Written with AI assistance, not audited |
| `work/` | Provenance: staging rows, verification ledgers (Crossref and arXiv answers with times), query logs, open-access locations |
| `exp/` | Mapping study, simulator and supervisor, and Colab notebooks (skeletons under `P2_nb/` are not run) |
| `scripts/` | Catalog verification, open-access lookup and the site builder |
| `tools/` | Reusable scripts with tests |
| `data-guide/` | Data set table, CSV and Markdown |
| `site/` | The website: static HTML, CSS and a little JavaScript; no external scripts, fonts or trackers |

## Citation and licence

Use "Cite this repository" on GitHub, or [CITATION.cff](CITATION.cff). If you rely on a paper found through the catalog, cite that paper. The repository is under the [MIT License](LICENSE); titles and bibliographic data belong to their publishers and authors, and the linked data sets have their own licences.

## Use of AI

The literature search, verification scripts, summaries, notebooks, website, the coding passes of the mapping study, the supervisor model, the analysis scripts, the tools and the data guide were produced with assistance from AI models (Anthropic Claude, run through the OpenCode agent tool) under the direction of the project owner. Notes and summaries have not been audited by an independent person.

## Contact

Please use [GitHub issues](https://github.com/ilkimaydar/phdthesisproject/issues). See [CONTRIBUTING.md](CONTRIBUTING.md) for how to report a wrong or missing entry.

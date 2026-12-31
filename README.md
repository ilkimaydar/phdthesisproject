<p align="center">
  <img src="assets/banner.svg" alt="Physical visual attacks on vehicle cameras: a road bend with amber light on the guardrail and a traffic sign with a sticker inside a detection box" width="100%">
</p>

# PhD thesis research: detecting physical visual attacks on object detection in autonomous vehicles

[![Tests](https://github.com/ilkimaydar/phdthesisproject/actions/workflows/tests.yml/badge.svg)](https://github.com/ilkimaydar/phdthesisproject/actions/workflows/tests.yml) [![Shield](https://github.com/ilkimaydar/phdthesisproject/actions/workflows/shield.yml/badge.svg)](https://github.com/ilkimaydar/phdthesisproject/actions/workflows/shield.yml) [![Licence: MIT](https://img.shields.io/badge/licence-MIT-0072B2)](LICENSE) ![Python 3.10 or newer, standard library](https://img.shields.io/badge/python-3.10%2B_stdlib_only-555555)

A sticker, a shadow, a reflection or a projected light can make a vehicle's camera miss a sign, read it wrongly, or see something that is not there. This PhD research by Ilkim Aydar asks whether cheap, explainable checks around an unchanged detector can notice such attacks, also at night and in bad weather. It is work in progress. This repository holds what is ready to use.

**Website:** [ilkimaydar.github.io/phdthesisproject](https://ilkimaydar.github.io/phdthesisproject/) · **Mirror:** [Hugging Face Space](https://huggingface.co/spaces/ilkimaydar/phdthesisproject)

## What you can use today

|  | What you get | Open |
|---|---|---|
| **Literature map** | 685 papers. Search by topic, year, role and open access | [Search it](https://ilkimaydar.github.io/phdthesisproject/literature.html) · [`catalog/`](catalog/) |
| **Mapping study** | 142 coded records on light-based attacks and defences for camera perception, agreement statistics and the analysis script | [`exp/P2_map/`](exp/P2_map/) |
| **Simulators** | Perception-level closed-loop simulator (no images) with a restrict-only supervisor, baselines and result tables | [`P2_sim/`](exp/P2_sim/) · [`P2_sim3/`](exp/P2_sim3/) · [`P2_sim4/`](exp/P2_sim4/) |
| **Tools** | Colab notebooks that carry their code, Word builders, reference formatting, number checks | [`tools/`](tools/) |
| **Data guide** | 32 public recordings for light, night and camera-attack research, with licence texts as read | [`data-guide/`](data-guide/) · [search](https://ilkimaydar.github.io/phdthesisproject/data.html) |

## Numbers at a glance

| Papers | Verified records | Topics | Coded in the mapping study | Data sets | Tools |
|---|---|---|---|---|---|
| 685 | 679 | 21 | 142 | 32 | 7 |

Counted from the files in this repository on 2026-12-31. "Verified" means that title, first author and year match a Crossref or arXiv record. It does not mean that the summary was checked by a person.

## How a paper gets into the catalog

```mermaid
flowchart LR
    A[Search by topic] --> B[Candidate paper]
    B --> C[Look up DOI in Crossref<br>or ID in the arXiv API]
    C --> D{Title, first author<br>and year match?}
    D -- yes --> E[Verified row]
    D -- no --> F[Marked as not verified,<br>fix or check by hand]
    E --> G[Catalog CSV and site]
    F --> G
```

## How a study is done here

```mermaid
flowchart LR
    I[Idea] --> N[Novelty attack:<br>search for work that<br>already did it]
    N -- already done --> I
    N -- still open --> P[Pilot on<br>open data]
    P --> F[Frozen<br>analysis plan]
    F --> C[Closed test data,<br>used once]
    C --> A[Independent<br>audits]
    A --> R[Code and results<br>released with the paper]
```

## Quick start

Python 3.10 or newer. Standard library only.

```bash
git clone https://github.com/ilkimaydar/phdthesisproject.git
cd phdthesisproject
python scripts/build_site.py site        # rebuild the website from the catalogs
python exp/P2_map/analyze.py exp/P2_map/coding_final.jsonl --agreement exp/P2_map/agreement.json   # recompute the mapping study
python -m unittest discover -s tools/tests   # test the tools
```

## Status

Experiments on real recordings are under way; code and results are released together with each paper.

What is published here today comes from a literature study and from a simulator that runs under stated assumptions. None of it is a result from a real vehicle, and nothing here is peer reviewed.

## Repository layout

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

This repository is exported from a private working folder by a script that copies an allow list of files and scans them for private data before every commit.

## Cite

Use the "Cite this repository" button on GitHub, or [CITATION.cff](CITATION.cff). If you rely on a paper found through the catalog, cite that paper.

## Licence

MIT License (see [LICENSE](LICENSE)). Paper titles, abstracts and other bibliographic data quoted in the catalogs belong to their publishers and authors. Data sets linked from this repository have their own licences.

## AI-use disclosure

The literature search, verification scripts, summaries, notebooks, website, drawings, the coding passes of the mapping study, the simulator, the analysis scripts, the tools and the data guide were produced with assistance from AI models (Anthropic Claude, run through the OpenCode agent tool) under the direction of the project owner. Catalog rows carry a machine-computed verification state; notes and summaries have not been independently audited by a human.

## Contact

Please use [GitHub issues](https://github.com/ilkimaydar/phdthesisproject/issues). See [CONTRIBUTING.md](CONTRIBUTING.md) for how to report a wrong or missing entry.

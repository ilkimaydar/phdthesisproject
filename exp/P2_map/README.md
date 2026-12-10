# exp/P2_map: mapping study of light-based attacks on camera perception, their benign look-alikes, and what defenses report

Material for a conference paper (ICMI 2027, paper 1). Everything here is derived from the project's literature catalog (`catalog/P2_*_catalog.csv`) and from open scholarly records (arXiv API, OpenAlex abstracts, arXiv HTML full texts for a validity probe). Third-party abstracts and full texts are NOT part of this folder: only short evidence phrases (at most 12 words) copied from them are kept, next to the code that was assigned.

## Pipeline (all steps are scripts in this folder or in scripts/)
1. `build_candidates.py`: screening pool of 270 merged catalog records (from 747 catalog rows, 666 unique records) -> `pool.tsv`.
2. `scripts/fetch_abstracts.py` (local, not exported): original abstracts of 245 pool records (arXiv, OpenAlex).
3. `CODEBOOK.md`: codebook v1. Two independent coders (language-model agents, Claude Sonnet 5.5) each coded all 270 records: `coder_C1.jsonl`, `coder_C2.jsonl` (validated by `validate_coding.py`).
4. `agreement.py` -> `agreement.json` (percent agreement and Cohen's kappa per field) and the adjudication worklist (41 items).
5. A third agent adjudicated the 41 items: `adjudication_decisions.tsv`, `adjudication_clarifications.md`.
6. `merge_final.py` -> `coding_final.jsonl` and `coding_final.tsv` (the final table: 142 included records).
7. Threat field for the 35 defenses (deliberate light attack versus natural lighting), two independent agents: `threat_T1.jsonl`, `threat_T2.jsonl`, merged by `merge_threat.py` -> `threat_final.jsonl`.
8. Full-text validity probe: 16 defenses with an arXiv HTML version were coded again from the full text by two agents blind to the abstract-level codes: `probe_P1.jsonl`, `probe_P2.jsonl`; `probe_compare.py` -> `probe_out.json`.
9. `analyze.py` -> `analysis_out.json` (every number quoted in the paper) and `analysis_tables.md`.

## Reproduce
`python exp/P2_map/analyze.py exp/P2_map/coding_final.jsonl --agreement exp/P2_map/agreement.json` (standard library only).

## Limits
Abstract-level coding under-reports what a paper states; the probe measures by how much. The corpus is purposive, not exhaustive. No human coder took part in the coding passes. See the paper.

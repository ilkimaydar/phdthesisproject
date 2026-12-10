# P2 LIT_OPT3 notes - light-attack literature, loose ends (Parts A, B, C)

Status: written by the LIT_OPT3 worker on 2026-12-10. NOT AUDITED: written by this agent; fresh-agent audit required. Every new row is an arXiv preprint (not peer reviewed) read at abstract level through the arXiv API record. "To our knowledge" applies to every gap statement below.

## What was added and changed (counts)
- Part C: 24 new rows, P2-P2801 to P2-P2824, all ARXIV_API_VERIFIED, 0 schema problems (work/LIT_OPT3/rows.jsonl, catalog/P2_LIT_OPT3_catalog.csv). Relevance: High 2 (P2-P2808, P2-P2816), Medium 22. Roles: ATTACK 6, DEFENSE 6, DETECTION 2, SURVEY 2, METHOD 5, DATASET 1, BENCHMARK 2. Defenses plus detectors: 8.
- Abstracts read for Part C: 32 arXiv records (4 batches of 8) chosen by title from the 260 OPTIC candidates that are in no rows file; 24 kept, 8 excluded (see Exclusions). The remaining 228 were screened by title only.
- One new row is a cross-task duplicate: P2-P2818 (AdvWT) is the preprint of P2-P731 (IEEE TDSC 2026, metadata-only there). Kept because it carries the abstract reading; cite the TDSC version.
- Part A (work/LIT_OPT2/rows.jsonl, backup work/LIT_OPT2/SUPERSEDED_rows.jsonl.pre_opt3_20261210): Crossref returned no abstract for any of the 20 metadata-only rows. arXiv title search found none of the six most likely titles (search itself was checked on a known paper). Abstract fragments from web search snippets of publisher, CVF, repository and index pages were enough for 14 rows, now read_level abstract with the source named in notes: P2-P2716, P2-P2718, P2-P2724, P2-P2725, P2-P2726, P2-P2727, P2-P2728, P2-P2730, P2-P2731, P2-P2732, P2-P2744, P2-P2746, P2-P2747, P2-P2748. Left metadata-only (snippets too thin): P2-P2733, P2-P2735, P2-P2736, P2-P2737, P2-P2738, P2-P2745. Numbers added only where a snippet states them: P2-P2731 (YOLOv8n accuracy down to 34 percent after transfer, from the paper text in a snippet), P2-P2748 (15 seen and 4 unseen corruption types), P2-P2744 (11 states, 2015-2024, in key_idea). rows_check LIT_OPT2: 48 rows, 0 problems, VERIFIED 44, ARXIV_API_VERIFIED 4 (unchanged). Fragments are partial abstracts, not full abstracts; a fresh reader should treat these 14 as a light abstract read.
- Part B: the 7 Crossref DOIs that LIT_OPT2 matched by title to 9 existing rows were looked up in Crossref (ledger work/LIT_OPT3/verify_ledger.jsonl). doi added (same title, first author and year): P2-P2625 (ICASSP 2025), P2-P2605 (IEEE ICME 2025), both in work/LIT_OPT/rows.jsonl, venue and peer_review updated; P2-P410 (ICCV Workshops 2021) in work/LIT_A4/rows.jsonl. All three now VERIFIED. Notes only, doi not added because the year differs: P2-P211 and P2-P509 (Sensors 2026, 10.3390/s26051737; preprint 2025); P2-P2613 (BMVC 2021, 10.5244/c.35.387; arXiv 2022); P2-P305 and P2-P440 (CVIU 2024, 10.1016/j.cviu.2023.103877; arXiv 2022). Not confirmed: P2-P525, whose Crossref candidate (ACM CCS 2026, 10.1145/3830454.3832618) has a changed title (Camera-based instead of Visual Perception) and year; NEEDS_VERIFY. Backups SUPERSEDED_rows.jsonl.pre_opt3_20261210 in work/LIT_OPT, LIT_A2, LIT_A3, LIT_A4, LIT_A5; rows_check of those five labels: 0 problems; the UNVERIFIED rows there were already UNVERIFIED (no ids) and were not touched.

## Uncomfortable findings first
1. Invisible infrared light can attack the motion cue itself. P2-P2808 drives optical-flow networks wrong in real time with infrared lights that people do not see. A slide 4 guard that leans on optical flow or temporal smoothness is a target, not only a witness. The abstract does not say which camera or filter was used.
2. Cross-modal agreement is attacked on purpose. P2-P2801 (MEC-Patch) is built to pass cross-modal verification; P2-P2802 (CamoShift) breaks the visible-infrared alignment that fusion relies on; P2-P2803 and P2-P2804 evade RGB-thermal detectors physically. A second-sensor consistency check is not a safe add-on for the guard without its own threat analysis.
3. Benign light already causes misses. P2-P2809 states that low light plus head- and tail-light glare makes visible detectors miss vehicles; P2-P2811 finds windshield glare and droplets among the cases where RGB fails. False alarms against these conditions remain the guard's main hurdle; none of the new defenses reports false alarms per hour (abstract level).
4. Nothing new on shadows. All shadow candidates in the OPTIC list were shadow detection or removal for remote sensing, faces or trees; no shadow-attack paper was among the unread records.

## Problem map (attack families with the papers that define them)
- Cross-modal visible-infrared physical attacks: P2-P2801, P2-P2802, P2-P2803, P2-P2804 (all 2025-2026 preprints).
- Infrared light against motion and flow estimation: P2-P2808.
- Natural-looking damage attacks on signs: P2-P2818 (= P2-P731).
- Camera-side non-optical corruption (electromagnetic signal injection): P2-P2817.
- Benign adverse light that looks like an attack: night glare P2-P2809, windshield glare P2-P2811, lens flare and wet-road reflections P2-P2819, headlight glare statistics P2-P2744 (Part A).

## Solution map (defense and detection families)
- Physics-prior consistency: P2-P2807 (thermal rank-order prior in training), P2-P2816 (physics-based vehicle behaviour model, temporal features, depth-camera attack).
- Self-consistency with clean-only calibration: P2-P2824 (random-subspace activation consistency, AUC 0.92 to 0.98 per abstract, digital).
- Multi-model agreement to flag unreliable frames: P2-P2811.
- Training-time robustness: P2-P2812 (adversarial teacher for fog and night), P2-P2821 (meta adversarial training, traffic-light detection), P2-P2820 (shape-prior transfer learning against tape, graffiti, illumination).
- Detect-and-restore: P2-P2815 (diffusion; heavy, about 1.2 s per image per the timing table in P2-P1410).
- Graceful degradation when a sensor is lost: P2-P2814.
- Benign-data generation for false-alarm tests: P2-P2813, P2-P2819, P2-P2823.
- Evaluation framework with sensor attack models: P2-P2822.

## Closest prior work to the owner's design slide (slide 4 lighting guard), ranked
1. P2-P2816 Anomaly Behavior Analysis (Abrar 2023): physics-based temporal consistency, detection without attack labels in the loop, real testbed data released. Differs: depth camera, vehicle-behaviour level, not visible-light lighting attacks.
2. P2-P2824 Random Subspace Analysis (Drenkow 2020): open-set, clean-only calibrated consistency score. Differs: digital attacks on classifiers.
3. P2-P2811 SWIR analysis (Mehra 2026): multi-model agreement to mine frames where the RGB camera is unreliable, including windshield glare. Differs: not an attack detector.
4. P2-P2807 KGAT (Zhao 2026): physics prior enforced as consistency. Differs: infrared, training-time.
The earlier closest works (Laser Guard P2-P442, infrared speckle detector P2-P309, morphological defense P2-P2729, per LIT_OPT2) remain closer; none of the new rows changes that ranking.

## What the new rows say about infrared and shadows for a visible-light guard
- Near-infrared light reaches some cameras and can carry adversarial patterns invisibly (P2-P2808). A visible-light guard should log whether its camera has an infrared-cut filter; without one, infrared injection is in scope and invisible to a human check.
- Thermal attacks (P2-P2803, P2-P2804, P2-P2806) act on a different sensor; they matter only if the vehicle fuses a thermal camera. For a visible-only guard they are a scope statement, not a test case.
- Cross-modal attacks (P2-P2801, P2-P2802) show that adding a second modality as a consistency check invites attacks on that check.
- Shadows: no new evidence (see finding 4).

## Gaps and what is left to test
- To our knowledge no new row reports false alarms per hour of a light-attack guard on benign night glare, flare or windshield glare.
- No row evaluates infrared-light injection against a visible-light traffic-sign or object detector with the infrared-cut filter stated.
- No row tests whether a temporal or flow-based guard cue survives an attacker who targets the flow estimator (P2-P2808 attacks flow, not a guard).
- Activation-aware tests (slow onset, P2-P2804) are named as a gap by P2-P2805.

## Problem cards (hypotheses, not results)
### Card 1. Does the guard's motion cue survive infrared light?
- Problem: an infrared light pattern can corrupt optical flow invisibly (P2-P2808), so a guard that trusts flow may be blinded.
- Contribution to test: a guard that combines flow with photometric cues keeps detection rate when the flow cue is attacked.
- Open-source starting point: torchvision optical flow model RAFT (BSD-3-Clause per torchvision; check the weights licence); the project simulator in exp/P2_sim for decision effects.
- Data and laptop fit: image-space injection of simulated infrared patterns into driving frames in Colab; inference fits a 6 GB laptop GPU; licence question: which driving video set allows modification and redistribution of results.
- Experiment workflow: (1) pick a benign clip set; (2) inject flow-targeted patterns into frames; (3) run the guard with and without the flow cue; (4) compare detection and false-alarm rates.
- Success measure: detection rate drop under flow attack below a threshold the owner sets, at unchanged false alarms.
- Sources: P2-P2808, P2-P2805, P2-P2816.
- Prior work: none seen that tests a guard under flow attack.

### Card 2. Clean-only calibration of the lighting guard
- Problem: binary attack classifiers overfit to seen attacks; open-set scoring calibrated on clean data avoids that (P2-P2824).
- Contribution to test: a self-consistency score calibrated only on clean and benign adverse-light frames reaches a fixed false-alarm rate on unseen light attacks.
- Open-source starting point: torchvision detectors (BSD-3-Clause); YOLOX (Apache-2.0). No Ultralytics code.
- Data and laptop fit: benign night and glare frames (P2-P2810 licence and access UNVERIFIED; P2-P2823 data location UNVERIFIED); scores computed on laptop GPU.
- Experiment workflow: (1) collect clean and benign adverse-light frames; (2) fit score thresholds at a target false-alarm rate; (3) test on held-out light attacks; (4) report detection at that rate.
- Success measure: detection rate on unseen attack types at the fixed false-alarm rate.
- Sources: P2-P2824, P2-P2811, P2-P2816.
- Prior work: P2-P2824 covers the idea for digital classifier attacks; the physical-light, detector setting is not covered in the rows read.

### Card 3. A benign adverse-light false-alarm set
- Problem: night glare, flare and windshield glare cause misses without an attacker (P2-P2809, P2-P2811), so a guard may alarm on them.
- Contribution to test: false alarms per hour of the guard on a benign set built from real and generated adverse-light frames.
- Open-source starting point: physics-based flare and reflection augmentation (P2-P2819 method), day-to-night translation (P2-P2813), SUSTechGAN generator (P2-P2823; YOLOv5 part not reused).
- Data and laptop fit: generation in Colab; licences of every source set must be read before use (UNVERIFIED for all three here).
- Experiment workflow: (1) list benign conditions; (2) assemble real frames where licences allow; (3) add generated frames; (4) run the guard and count alarms per hour of video.
- Success measure: false alarms per hour below the owner's threshold.
- Sources: P2-P2809, P2-P2810, P2-P2811, P2-P2813, P2-P2819, P2-P2823, P2-P2744.
- Prior work: robustness papers improve detection under these conditions but none measures guard false alarms (abstract level).

### Card 4. Is a second-sensor agreement check safe?
- Problem: cross-modal attacks are built to keep or to break modality agreement (P2-P2801, P2-P2802).
- Contribution to test: written threat analysis, then a simulated test of whether a cross-modal check adds detection without adding a new attack path.
- Open-source starting point: project simulator exp/P2_sim (CPU).
- Data and laptop fit: CPU simulation only; no thermal data downloaded.
- Experiment workflow: (1) model the check as a sensor in the simulator; (2) add an attacker that controls agreement; (3) sweep attacker power; (4) compare collision and false-brake rates.
- Success measure: net benefit of the check under the stated attacker.
- Sources: P2-P2801, P2-P2802, P2-P2803, P2-P2814, P2-P2806.
- Prior work: attack papers exist; a defense-side cost-benefit of cross-modal checks was not seen.

## Datasets, benchmarks and code seen
- RASMD, 100,000 RGB-SWIR pairs (P2-P2810); access per P2-P2811 is on request; licence UNVERIFIED.
- Code: https://github.com/comsee-research/swir-adverse-env-analysis (P2-P2811, named in the abstract, not opened, UNVERIFIED).
- Depth-camera attack dataset said to be public (P2-P2816, location not seen).
- SUSTechGAN code and data on a project page (P2-P2823, location not seen).
- CamoShift code announced (P2-P2802, not seen).
- Foggy Cityscapes used by P2-P2812.

## Leads not confirmed
- P2-P525 published version (ACM CCS 2026 candidate with a changed title): NEEDS_VERIFY.
- Published versions of the new preprints were not searched (budget).
- First author of P2-P2806 is returned by the arXiv API as "Aaryan"; may be a given name.
- Six LIT_OPT2 rows still metadata-only (listed above).

## Abstracts found for rows owned by other tasks (data for the coordinator)
- P2-P2003 bAdvertisement (LIT_X11, metadata-only there): the arXiv abstract (2202.10080, read via the LIT_OPT3 ledger) says a phantom road sign embedded in a print advertisement made a car with Mobileye 630 PRO give a false slow-down notification, and that detectors ignore colour and context; countermeasures discussed. Not added as a row (duplicate).
- P2-P731 AdvWT: abstract now in P2-P2818.

## Exclusions
- Read and excluded (8): CDUPatch 2504.10888 (aerial drone imagery), VIPatch 2607.23292 (faces), AdvDyn 2610.22434 (military thermal only), Munir 2006.00821 (thermal-only detection), Fu 2105.05011 (fixed surveillance night-to-day, overlaps P2-P2813), bAdvertisement 2202.10080 (already P2-P2003), Dirty Road 2009.06701 (lane centering, printed patch, not light), Sultana 2210.10233 (classic lane CV).
- Excluded by title: thermal-only infrared attacks on person detectors (about 12, e.g. infrared patches, curves, blocks, geometry, clothing), face recognition, shadow detection and removal, remote sensing and SAR, LiDAR-only and radar, wireless and covert channels, language models, physics and astronomy matches, medical imaging.
- No record text contained instructions.

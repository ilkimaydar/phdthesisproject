# CODEBOOK v1: mapping study of light-based attacks on camera perception, their benign look-alikes, and what defenses report

Unit of coding: one record of exp/P2_map/pool.tsv (a merged catalog record). Text you may use: the catalog fields of the record (key_idea, method, data, reported_result, relation_to_project, notes; these are earlier agents' paraphrases) and, when present, the original abstract in work/MAP/abstracts.jsonl (field `abstract`). Use nothing else: no web, no memory of the paper, no other coder's files.

Output: one JSON object per record, one per line (UTF-8), fields as below. `null` for fields that do not apply.

## 1. Screening
- `include`: "Y" or "N".
- Y when ALL hold:
  - (L) the main subject is light (visible or near-infrared) reaching a camera: as an attack medium, or as a benign lighting phenomenon (glare, flare, flicker, exposure change, low light or night, shadow) studied in connection with recognition performance;
  - (P) the target is camera-based perception (image classification, detection, segmentation, tracking, optical flow, depth, or a driving stack; vehicle-related or generic);
  - (S) the record is an attack, a defense or detector or mitigation, a resource (dataset, benchmark, simulator, metric), an analysis or correction of benign lighting effects on perception, or a survey of these.
- N otherwise, with `exclude_reason` (required when N):
  - NO_LIGHT_MEDIUM: the attack or defense is not based on light (printed patches, stickers, clothing, camouflage, purely digital pixel perturbations, generic adversarial examples). A retro-reflective or mirror patch DOES count as light (reflection).
  - NO_CAMERA: LiDAR, radar, audio, text, medical imaging, remote sensing, face recognition and similar.
  - NO_PERCEPTION: image processing without a recognition target and without a link to perception performance (pure shadow removal, pure image enhancement).
  - OTHER: say why in `note`.
- When the screening is clear from the title and the catalog key idea, set `include` and stop (all other fields null).

## 2. Type (included records)
- `type`: ATTACK, DEFENSE, BENIGN, RESOURCE or SURVEY.
  - ATTACK: proposes or demonstrates an attack using light.
  - DEFENSE: a detector, restoration, filter, hardening, consistency check or runtime monitor against light attacks (or against lighting effects when framed as robustness).
  - BENIGN: studies benign lighting (flare, glare, flicker, exposure, night, shadow) effects on perception or their correction, without an attack frame.
  - RESOURCE: dataset, benchmark, simulator or metric.
  - SURVEY: survey, systematization or review (not coded further: set mechanism, medium, task and all descriptors to null).
- `secondary_type`: the other role when a paper clearly does two things (for example an attack paper with a full countermeasure section), else "".

## 3. Mechanism (ATTACK, DEFENSE, RESOURCE: the light mechanism addressed; BENIGN: the attack mechanism whose benign look-alike it is)
- PROJECTED: projectors, screens, billboards or displays showing patterns or objects.
- LASER_SPOT: laser beams or focused visible light spots aimed at the camera or scene.
- FLICKER_RS: modulated or pulsed light, LED flicker or PWM, rolling-shutter stripes, strobing.
- FLARE_EXPOSURE: lens flare and ghosting, glare, blinding or saturation, auto-exposure or HDR manipulation, brightness change. Use it also for benign low light or night.
- REFLECTION: mirrors, specular or retro-reflective materials, reflected sun or flashlight patches.
- INFRARED: infrared or near-infrared light, IR LEDs or lasers, IR-cut filter issues.
- SHADOW_NATURAL: shadows or natural-light patterns (sun, shade) as the medium.
- CAMERA_OPTICS: lens-attached or in-camera optical elements (lens stickers, scratches, optical masks, auxiliary optics).
- MULTI: several families without a primary one (typical for benchmarks and general defenses).
- OTHER_LIGHT: light-based but none of the above.

## 4. Setting (included, not SURVEY)
- `medium`: PHYSICAL (real light source and real camera in the evaluation), SIMULATED (simulator or digital emulation only), BOTH, or NA.
- `task`: CLASSIFICATION (for example a sign classifier), DETECTION, SEG_LANE (segmentation or lane), TRACKING_FLOW (tracking, optical flow, depth, SLAM), PIPELINE (a whole driving stack or a commercial driver-assistance product), OTHER, NA.

## 5. Attack descriptors (type ATTACK; else null). Each "Y", "N" or "U" (unclear)
- `a_phys`: evaluated with a real light source and a real camera.
- `a_motion`: evaluated from a moving vehicle or camera, or in a driving trial.
- `a_stealth`: the text claims it is inconspicuous to humans or looks like natural light.
- `a_commercial`: tested on a commercial driver-assistance or camera product, not only on open models.

## 6. Defense descriptors (type DEFENSE; else null)
- `d_family`: DETECTOR (flags attacks or anomalies), RESTORATION (removes or repairs the effect), OPTICAL_HW (filter, polarizer, sensor-side hardware), TRAINING (robust training or augmentation), CONSISTENCY (temporal, multi-sensor or physical consistency checks), MONITOR (uncertainty or runtime monitor), OTHER.
- Evidence flags, each "Y", "N" or "U". "Y" needs an evidence phrase of at most 12 words quoted from the text you read. "N" means the text you read does not state it (this is NOT proof that the paper omits it). "U" means unclear.
  - `d_fa`: states a false-positive or false-alarm rate, or accuracy or performance on clean (benign) inputs.
  - `d_benign`: states a test against benign lighting variations used as hard negatives (natural flicker, flare, glare, exposure jumps, headlights, tunnel exits). Evaluating "at night" alone is not enough.
  - `d_lat`: states latency, runtime, frames per second or hardware timing.
  - `d_abst`: the output includes an abstain, uncertain or warning level, or a rejection option.
  - `d_adapt`: considers an attacker who knows the defense.
  - `d_real`: evaluated on real recordings of real light attacks (not only simulation or emulation).
  - `d_code`: states that code or data are released.
- `ev_fa`, `ev_benign`, `ev_lat`, `ev_abst`, `ev_adapt`, `ev_real`, `ev_code`: the evidence phrase (at most 12 words, copied from the text) when the flag is "Y"; otherwise "".

## 7. Benign descriptors (type BENIGN; else null)
- `b_effect`: FLICKER_PWM, FLARE_GLARE, EXPOSURE_HDR, LOW_LIGHT_NIGHT, SHADOW, HEADLIGHT_EMERGENCY or OTHER.
- `b_data`: REAL, SYNTHETIC, BOTH or NA.

## 8. Meta (every included record)
- `basis`: "ABSTRACT" when an original abstract was available and read, else "CATALOG_ONLY".
- `confidence`: "H", "M" or "L".
- `note`: at most 25 words, optional.

## Record layout (all keys always present)
paper_id, include, exclude_reason, type, secondary_type, mechanism, medium, task, a_phys, a_motion, a_stealth, a_commercial, d_family, d_fa, d_benign, d_lat, d_abst, d_adapt, d_real, d_code, ev_fa, ev_benign, ev_lat, ev_abst, ev_adapt, ev_real, ev_code, b_effect, b_data, basis, confidence, note.

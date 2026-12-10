# MAP_ADJ clarifications: decision rules applied to the 41 disputed items

Single adjudicator, 2026-12-10, CODEBOOK v1. Text used: catalog fields and the original abstract only. Agreed fields were copied unchanged and were not re-screened.

## Screening
1. Adverse-condition work (weather plus lighting) is included only when a lighting condition (night, low light, glare, exposure) is a central named condition with its own reported evidence, or at least half of the evaluated conditions. One lighting condition among three or more weather-type conditions, or only a mention of night with fog-only results, is excluded as OTHER. Examples: P2-P1603 (N, night is one of four conditions), P2-P2812 (N, fog-only results), P2-P1617 (stays Y: fog and low light are the two conditions).
2. Thermal-infrared imaging (thermal radiation, not visible or near-infrared light reaching the camera) is not light in the sense of criterion L; a record whose method operates on thermal images is excluded as OTHER with the note "thermal". A rig that merely adds a thermal camera next to RGB cameras was left as the coders agreed (P2-P2420). Example: P2-P2809 (N).
3. A camera-side change that alters image geometry or scale (zoom) and not the light reaching the sensor is NO_LIGHT_MEDIUM, even though it sits in the camera optics. Mirror, retro-reflective, lens-sticker, mask and diffractive elements stay in scope because they change the light. Example: P2-P2723 (N).
4. A defense that is generic to any physical change of the target (sticker, light or shadow only listed as examples of attacks) is NO_LIGHT_MEDIUM. Example: P2-P210 (N).

## Type
5. Mitigation of a lighting effect without an attack is DEFENSE only when the paper frames it as robustness or hardening against that effect (resilience, robust to illumination change, defense wording); otherwise it is BENIGN (analysis, correction by hardware or control, no robustness frame). Examples: P2-P334 (DEFENSE, "resilience against glare"), P2-P2623 (BENIGN, LiDAR-triggered headlights, energy and detection accuracy), P2-P424 (BENIGN, agreed).
6. For a BENIGN record, defense fields (d_*, ev_*) are null and attack fields are null; for a DEFENSE record, benign fields (b_effect, b_data) are null. When type changes, the whole dependent field group changes with it (P2-P334, P2-P2623).

## Setting and task
7. medium for BENIGN records follows b_data: REAL gives PHYSICAL, SYNTHETIC gives SIMULATED, BOTH gives BOTH, NA gives NA. Example: P2-P242 (BOTH).
8. medium is NA when the text does not state whether the light or the attack images were real or emulated; SIMULATED is used only when the text says simulation, emulation or synthetic data. Examples: P2-P316, P2-P341, P2-P424.
9. A simulator used only inside the attack optimisation does not make the evaluation BOTH; BOTH needs a separately reported digital or simulated evaluation next to the physical one. Example: P2-P2606 (PHYSICAL, patterns physically projected onto real scenes).
10. task is the perception task attacked or protected. The task stays NA when no recognition task is evaluated (restoration scored by image quality, flicker metrics, flicker simulators). It is OTHER when a task exists but is not one of the listed types or is only called "a deep network", when several tasks are evaluated separately with no integrated stack (vision-language models, multi-task glare study), and for off-road robot mobility. PIPELINE is reserved for an integrated driving stack or driver-assistance product. Examples: P2-P2617, P2-P2633, P2-P2712 (NA); P2-P2620, P2-P2622, P2-P334, P2-P2420 (OTHER); P2-P422 (DETECTION, blinding aims at object detection failure).

## Attack descriptors
11. a_phys follows medium: Y for PHYSICAL or BOTH when the physical part is reported (a real-sign test with natural light sources counts); N for SIMULATED. Example: P2-P345 (Y).
12. a_stealth: Y only for an explicit claim of invisibility to humans, imperceptibility, or looking like a genuine or natural light source. U for hedged or conditional claims ("in some cases may be unnoticeable") or for harder-to-detect-by-detectors or dormant-until-triggered claims. N when the text is silent. Examples: P2-P2711 (Y, appears as a genuine light source), P2-P413 and P2-P307 and P2-P408 (U), P2-P432 and P2-P2721 and P2-P2622 (N).
13. a_motion: Y only for a moving vehicle, moving camera or driving trial that is described. U when the evaluation is dynamic without a camera or vehicle motion being stated (varying object speed, controlled dynamic scenario, simulator collision assessment). N when the text only says dynamics in the motivation, or physical tests with no motion. Examples: P2-P2808 and P2-P525 (U), P2-P2603 and P2-P2702 and P2-P2614 (N).

## Defense descriptors
14. d_real for defenses against a benign lighting effect (tunnel exit, HDR, dark road) counts real recordings of that effect; for defenses against attacks it needs real recordings of real light attacks. U when real data are named but their link to real attacks is not stated; N when nothing real is named. Examples: P2-P2715, P2-P2717, P2-P2734, P2-P2743 (Y); P2-P2718 and P2-P422 (U); P2-P341 (N).
15. d_fa: Y only for a stated clean-input or functionality-preserving figure; U when the text says the method also handles normal images without a figure. Examples: P2-P2703 (Y, functionality-preserving rate 100 percent), P2-P1617 (U).
16. d_benign: Y when the test set is built from named benign lighting conditions (tunnel entrances, extreme lighting, backlight); U when only varied ambient illumination is mentioned; N when benign light appears only in the mechanism description. Examples: P2-P2734 (Y), P2-P2633 (U), P2-P2703 (N).
17. d_lat: Y for a stated timing, frame rate or low-latency claim, including a microsecond reaction time of a hardware controller. Example: P2-P2715.
18. d_family: OTHER for a method that works inside the detector feature domain or combines keypoint learning with loop closure; RESTORATION only for repairing the image. Examples: P2-P2718, P2-P2743 (OTHER).

## Flags for the coordinator (agreed records, not adjudicated)
- P2-P2811 (agreed include Y): RGB versus SWIR over four weather conditions; by rule 1 it would be a borderline exclusion.
- P2-P2617, P2-P2633 (agreed include Y): restoration judged by image quality with no recognition task; by CODEBOOK NO_PERCEPTION they are borderline.
- SWIR (P2-P2811) and thermal (P2-P2420) sit at the edge of the visible and near-infrared scope.

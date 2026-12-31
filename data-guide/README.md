# Public recordings for light, night and camera-attack research

32 public data sets: what was recorded, how much, with which labels and camera, under which licence, and how to get it.

> **Read the licence at the source before you use, share or publish anything.** The licence entries are short notes of what was found on the date shown, not legal advice. "Unknown" means that no statement was found. Sizes and access can change.

The same table as [datasets.csv](datasets.csv), and searchable on the [website](https://ilkimaydar.github.io/phdthesisproject/data.html). Wrong or missing entry? [Open an issue](https://github.com/ilkimaydar/phdthesisproject/issues/new/choose).

## Overview

### Camera attacks with light

| Data set | Licence | Access |
|---|---|---|
| [LaserMark](#lasermark) | No licence file in the repository | Public git repository, no login |
| [GTSRB-IR-100](#gtsrb-ir-100) | MIT (repository) | Public git repository, no login (folder dataset/gtsrb-ir-100) |
| [They See Me Rollin': patterns and videos](#rolling-shutter-patterns) | GPL-3.0 (repository) | Public git repository, no login |
| [Laser pointer spot: annotated RGB images](#laser-pointer-spots) | CC BY 4.0 (Zenodo record) | Zenodo, no login |
| [GhostBusters phantom signs](#ghostbusters) | Code: MIT. Terms of the data: unknown | All 3 download links in the repository returned HTTP 404 on 2026-12-30; no copy found in forks, author pages, Zenodo or Hugging Face |
| [SLAP: short-lived projector attack](#slap) | GPL-3.0 (repository) | GitHub release file, no login |
| [Invisible Reflections: infrared laser (NDSS 2024)](#invisible-reflections) | Unknown | The project page has no data link; ask the authors |
| [SPAA projector-camera data](#spaa) | Academic, non-commercial research only (LICENSE file) | Download link on the authors' data page |
| [AdvLB data](#advlb) | Code: MIT. Terms of the images: unknown | File link in the repository |

### Night, glare and weather: images

| Data set | Licence | Access |
|---|---|---|
| [INTSD: Indian night-time traffic signs](#intsd) | CC BY-NC 4.0 (dataset card) | Hugging Face, not gated |
| [GLARE: signs under sun glare](#glare) | CC BY 4.0 (README) | Public Google Drive folder linked from the repository, no login |
| [CCTSDB 2021](#cctsdb-2021) | GPL-3.0 (repository LICENSE file); terms of the images not stated | Public Google Drive folder linked from the repository, no login |
| [CNTSSS: Chinese night signs](#cntsss) | No licence statement found | Public Google Drive file linked from the repository, no login |
| [CURE-TSR](#cure-tsr) | CC BY 4.0 (Zenodo record) | Zenodo, no login |
| [Dark Zurich](#dark-zurich) | Non-commercial research (unverified) | ETH Zurich server, no login |

### Night driving: video and sequences

| Data set | Licence | Access |
|---|---|---|
| [PVDN: Provident Vehicle Detection at Night](#pvdn) | CC BY-NC-ND 4.0 | Kaggle; downloaded without an account on 2026-12-30 |
| [PVDN-Urban](#pvdn-urban) | Unknown: the platform metadata says 'unknown' and no licence file was found | Kaggle, no login |
| [comma2k19](#comma2k19) | MIT | Hugging Face, no login |
| [BDD100K (validation part)](#bdd100k) | BDD100K licence (University of California): education, research and not-for-profit use and distribution, with the licence notice | Official download page; an unofficial mirror is on Hugging Face |
| [NightOwls](#nightowls) | Non-commercial; publications allowed, no redistribution | Oxford server, no login |
| [Boreas](#boreas) | CC BY 4.0 (AWS open data registry) | Public cloud storage |
| [nuScenes](#nuscenes) | Own terms of use that must be accepted | Open storage bucket; use requires agreeing to the terms |
| [KAIST multispectral pedestrian](#kaist-multispectral) | Unknown | Google Drive links |
| [CULane](#culane) | Non-commercial | Google Drive links |
| [ONCE](#once) | CC BY-NC-SA with extra terms | Google Drive links |
| [4Seasons](#4seasons) | Unknown | Registration form |
| [Oxford RobotCar](#oxford-robotcar) | Not read | Withdrawn until further notice (notice on the dataset site dated 2026-10-22) |
| [Waymo Open Dataset](#waymo-open) | Own licence agreement | Account and licence agreement |
| [Zenseact Open Dataset (ZOD)](#zod) | CC BY-SA 4.0 | Download link on request by e-mail; torrents are also offered |
| [aiMotive traffic light and sign](#aimotive-lights-signs) | Non-commercial research | The authors state that it is temporarily unavailable |

### Traffic signs in ordinary light

| Data set | Licence | Access |
|---|---|---|
| [TT100K (Tsinghua-Tencent 100K)](#tt100k) | CC BY-NC (project page) | Download from the project page, no login |
| [LISA Traffic Sign](#lisa-signs) | Augmented copy on Zenodo: CC BY-NC 1.0 (set by the uploader); original terms unknown | The original university page returned HTTP 404 on 2026-12-30; third-party copies only |

## Details

<a id="lasermark"></a>

### LaserMark

| | |
|---|---|
| Group | Camera attacks with light |
| Recorded | Photos of real Chinese traffic signs with a handheld red, green or blue laser spot, and clean photos of signs |
| Size | 959 JPG images: 792 with a laser colour code (red 273, green 263, blue 256), 167 with the clean code; about 737 MB |
| Labels | 39 TT100K sign codes and 'unknown'; a letter in the file name gives the laser colour or marks a clean photo |
| Camera | iPhone 12 mini (image headers and arXiv 2412.03993) |
| Licence | No licence file in the repository (read 2026-12-30) |
| Access | Public git repository, no login |
| Link | <https://github.com/S3L-official/LaserMark> |
| Facts from | Repository file list, file names, headers of sampled images |

<a id="gtsrb-ir-100"></a>

### GTSRB-IR-100

| | |
|---|---|
| Group | Camera attacks with light |
| Recorded | Photos of signs under ambient light and the same view with an added 808 nm infrared source |
| Size | 100 PNG images: 50 with infrared, 50 without; about 5 MB |
| Labels | Yield, stop, speed 20/50/100 (controlled); yield, stop, turn right, no entry, speed 30 (real signs); distance and lux in the file name |
| Camera | Unknown for this set; the paper names a Raspberry Pi Camera Module 3 without infrared filter for its physical attacks |
| Licence | MIT (repository) (read 2026-12-30) |
| Access | Public git repository, no login (folder dataset/gtsrb-ir-100) |
| Link | <https://github.com/RUB-InfSec/infrared_perturbations> |
| Facts from | Repository file list; arXiv 2509.02042, appendix B |

<a id="rolling-shutter-patterns"></a>

### They See Me Rollin': patterns and videos

| | |
|---|---|
| Group | Camera attacks with light |
| Recorded | Stripe patterns that a modulated laser produces on a CMOS camera, and short profiling videos; not recordings of road signs |
| Size | 507 PNG patterns (1280 x 720) and 10 MKV videos; about 93 MB and 12 MB |
| Labels | Grouped by pattern folder; no clean pairs |
| Camera | Axis and Logitech cameras (folder names and README) |
| Licence | GPL-3.0 (repository) (read 2026-12-30) |
| Access | Public git repository, no login |
| Link | <https://github.com/ssloxford/they-see-me-rollin> |
| Facts from | Repository file list, README, image headers |

<a id="laser-pointer-spots"></a>

### Laser pointer spot: annotated RGB images

| | |
|---|---|
| Group | Camera attacks with light |
| Recorded | Laser pointer dots on surfaces of various materials, recorded for robot pointing and not as an attack |
| Size | 385 images (RealSense D435) and 56 (smartphone); 71 MB |
| Labels | One class (laser spot), COCO and YOLO formats |
| Camera | Intel RealSense D435; a smartphone |
| Licence | CC BY 4.0 (Zenodo record) (read 2026-12-30) |
| Access | Zenodo, no login |
| Link | <https://zenodo.org/records/15230870> |
| Facts from | Zenodo record |

<a id="ghostbusters"></a>

### GhostBusters phantom signs

| | |
|---|---|
| Group | Camera attacks with light |
| Recorded | Projected and real road signs filmed at night with a dashcam (per the README) |
| Size | Unknown |
| Labels | Road signs; folders real, real_nosign and fake (per the README) |
| Camera | Xiaomi dashcam |
| Licence | Code: MIT. Terms of the data: unknown (read 2026-12-30) |
| Access | All 3 download links in the repository returned HTTP 404 on 2026-12-30; no copy found in forks, author pages, Zenodo or Hugging Face |
| Link | <https://github.com/ymirsky/GhostBusters> |
| Facts from | README, link checks, list of forks |

<a id="slap"></a>

### SLAP: short-lived projector attack

| | |
|---|---|
| Group | Camera attacks with light |
| Recorded | Release archive with projection images, profiling tables, models and sign crops; apart from 3 small test crops, no camera recordings of the attack |
| Size | About 1.47 GB (57,985 archive entries) |
| Labels | Stop, give way, bottle |
| Camera | Not applicable (digital files) |
| Licence | GPL-3.0 (repository) (read 2026-12-30) |
| Access | GitHub release file, no login |
| Link | <https://github.com/ssloxford/short-lived-adversarial-perturbations> |
| Facts from | Release listing and archive index |

<a id="invisible-reflections"></a>

### Invisible Reflections: infrared laser (NDSS 2024)

| | |
|---|---|
| Group | Camera attacks with light |
| Recorded | Infrared laser reflections on road signs |
| Size | Unknown |
| Labels | Stop and speed limit signs |
| Camera | Unknown |
| Licence | Unknown (read 2026-12-30) |
| Access | The project page has no data link; ask the authors |
| Link | <https://sites.google.com/view/secure-safe-ai/ilr-attack> |
| Facts from | Project page |

<a id="spaa"></a>

### SPAA projector-camera data

| | |
|---|---|
| Group | Camera attacks with light |
| Recorded | Camera captures of projector-lit everyday objects (not signs or vehicles) |
| Size | About 3.25 GB |
| Labels | ImageNet object classes |
| Camera | Laboratory projector-camera rig |
| Licence | Academic, non-commercial research only (LICENSE file) (read 2026-12-30) |
| Access | Download link on the authors' data page |
| Link | <https://github.com/BingyaoHuang/SPAA> |
| Facts from | README, data README, LICENSE file |

<a id="advlb"></a>

### AdvLB data

| | |
|---|---|
| Group | Camera attacks with light |
| Recorded | Digital ImageNet query images; not physical recordings |
| Size | 127 MB archive |
| Labels | ImageNet classes |
| Camera | None (digital images) |
| Licence | Code: MIT. Terms of the images: unknown (read 2026-12-30) |
| Access | File link in the repository |
| Link | <https://github.com/RjDuan/Advlight> |
| Facts from | Repository and file page |

<a id="intsd"></a>

### INTSD: Indian night-time traffic signs

| | |
|---|---|
| Group | Night, glare and weather: images |
| Recorded | Night and day road images in India, with traffic-sign boxes on the night images |
| Size | Night: 6,004 images (5,161 action camera, 843 smartphone; 1,085 in rain), 3.83 GB. Day: 926 images in the archive (the card says 1,012), 1.51 GB. 4,000 night images without signs are announced, not yet uploaded |
| Labels | 41 classes (37 signs, 4 distractors), COCO boxes for night images; device and weather per image |
| Camera | AKASO EK7000 action camera; iPhone, Samsung and Pixel phones; faces and plates blurred |
| Licence | CC BY-NC 4.0 (dataset card) (read 2026-12-30) |
| Access | Hugging Face, not gated |
| Link | <https://huggingface.co/datasets/SIR-Lab/INTSD> |
| Facts from | Dataset card, metadata file, archive listings |

<a id="glare"></a>

### GLARE: signs under sun glare

| | |
|---|---|
| Group | Night, glare and weather: images |
| Recorded | US traffic signs under sun glare, from dashcam video |
| Size | 2,157 images from 33 videos, 189 tracks |
| Labels | 41 sign tags; annotation file with origin video and track |
| Camera | Three dashboard cameras around Orlando (1080p forward, 480p rearward in the paper); GoPro file names on 10 videos |
| Licence | CC BY 4.0 (README) (read 2026-12-30) |
| Access | Public Google Drive folder linked from the repository, no login |
| Link | <https://github.com/NicholasCG/GLARE_Dataset> |
| Facts from | README, folder listing, annotation file, arXiv 2209.08716 |

<a id="cctsdb-2021"></a>

### CCTSDB 2021

| | |
|---|---|
| Group | Night, glare and weather: images |
| Recorded | Chinese road images with traffic-sign boxes; test images labelled by condition |
| Size | Test: 1,500 images (night 500, sunny 400, cloudy 300, rain 160, snow 100, fog 40) and 500 without signs; training about 16,356. Test 281 MB, training 1.2 GB |
| Labels | 3 classes (mandatory, prohibitory, warning), XML; one folder per condition |
| Camera | Mixed video sources, not stated |
| Licence | GPL-3.0 (repository LICENSE file); terms of the images not stated (read 2026-12-30) |
| Access | Public Google Drive folder linked from the repository, no login |
| Link | <https://github.com/csust7zhangjm/CCTSDB2021> |
| Facts from | README, folder listing, archive index |

<a id="cntsss"></a>

### CNTSSS: Chinese night signs

| | |
|---|---|
| Group | Night, glare and weather: images |
| Recorded | Night traffic-sign images from 17 Chinese cities |
| Size | 4,062 images (paper); 885 MB |
| Labels | 3 classes (prohibitory, mandatory, warning) |
| Camera | Not stated |
| Licence | No licence statement found (read 2026-12-30) |
| Access | Public Google Drive file linked from the repository, no login |
| Link | <https://github.com/linzy88/YOLO-LLTS> |
| Facts from | README, file page, arXiv 2503.13883 |

<a id="cure-tsr"></a>

### CURE-TSR

| | |
|---|---|
| Group | Night, glare and weather: images |
| Recorded | Traffic-sign crops from real (BelgiumTS) and rendered sources, with 12 kinds of digitally added challenge at 5 levels |
| Size | Over 2 million images (record); 4.9 GB |
| Labels | 14 sign classes; challenge type and level in the file name |
| Camera | BelgiumTS vehicle cameras; rendered scenes (Unreal Engine) |
| Licence | CC BY 4.0 (Zenodo record) (read 2026-12-30) |
| Access | Zenodo, no login |
| Link | <https://zenodo.org/records/3903066> |
| Facts from | Zenodo record |

<a id="dark-zurich"></a>

### Dark Zurich

| | |
|---|---|
| Group | Night, glare and weather: images |
| Recorded | Road images in Zurich at day, twilight and night, matched by GPS |
| Size | 8,779 images (2,416 night, 2,920 twilight, 3,041 day without labels, 201 annotated night images); training set 16.6 GB |
| Labels | Semantic segmentation with a traffic-sign class; no sign boxes |
| Camera | GoPro Hero 5 |
| Licence | Non-commercial research (unverified) (licence text not read) |
| Access | ETH Zurich server, no login |
| Link | <https://trace.ethz.ch/publications/2019/GCMA_UIoU/> |
| Facts from | Download addresses and paper |

<a id="pvdn"></a>

### PVDN: Provident Vehicle Detection at Night

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Grayscale image sequences of rural roads in Germany at night, from a test vehicle. The folders named 'day' and 'night' are short and long exposure, both recorded at night |
| Size | 59,746 frames (1280 x 960) in 346 sequences, 55.3 minutes; 18 frames per second for each exposure setting; 38.4 GB |
| Labels | Key points on vehicles and on their light reflections, with a tag per image; no bounding boxes, ego speed, map, GPS or calibration |
| Camera | Unknown |
| Licence | CC BY-NC-ND 4.0 (read 2026-12-30) |
| Access | Kaggle; downloaded without an account on 2026-12-30 |
| Link | <https://www.kaggle.com/datasets/saralajew/provident-vehicle-detection-at-night-pvdn> |
| Facts from | Archive index, annotation files, arXiv 2105.13236 |

<a id="pvdn-urban"></a>

### PVDN-Urban

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Night driving in two medium-sized German cities |
| Size | 140 scenes (105 train, 21 validation, 14 test), 14,688 colour frames (1920 x 1080), 19.1 GB; frame rate not found in any open source |
| Labels | Binary reflection mask per frame and a flag for a visible oncoming vehicle; no vehicle boxes in the release |
| Camera | Automotive cameras: front narrow (97 scenes), front wide (17), front right (15), front left (11) |
| Licence | Unknown: the platform metadata says 'unknown' and no licence file was found (read 2026-12-30) |
| Access | Kaggle, no login |
| Link | <https://www.kaggle.com/datasets/lukasewecker/pvdn-urban> |
| Facts from | Archive files; paper doi 10.1109/icip51287.2024.10647873 |

<a id="comma2k19"></a>

### comma2k19

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Freeway driving in California (I-280), day and night |
| Size | Night part: about 9.15 hours in 551 one-minute segments from 51 routes |
| Labels | Vehicle logs with speed, and radar; no object labels |
| Camera | One forward colour camera, 20 frames per second |
| Licence | MIT (read 2026-12-30) |
| Access | Hugging Face, no login |
| Link | <https://github.com/commaai/comma2k19> |
| Facts from | Segment list and files |

<a id="bdd100k"></a>

### BDD100K (validation part)

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | US city, residential and highway driving by many drivers, day and night |
| Size | 10,000 clips of 40 s (720p, 30 frames per second); 3,929 at night, 43.7 hours (highway 11.2, residential 3.1, city 28.7) |
| Labels | Object boxes on one key frame per clip, time of day and scene; signs without sign type |
| Camera | Many consumer cameras |
| Licence | BDD100K licence (University of California): education, research and not-for-profit use and distribution, with the licence notice (read 2026-12-30) |
| Access | Official download page; an unofficial mirror is on Hugging Face |
| Link | <https://doc.bdd100k.com/download.html> |
| Facts from | Dataset files and documentation |

<a id="nightowls"></a>

### NightOwls

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Urban night driving, annotated for pedestrians |
| Size | Test and validation: 155,824 frames (about 2.6 hours); training set 135 GB |
| Labels | Pedestrians and two-wheelers; no vehicle labels |
| Camera | Colour camera |
| Licence | Non-commercial; publications allowed, no redistribution (read 2026-12-30) |
| Access | Oxford server, no login |
| Link | <https://www.nightowls-dataset.org/> |
| Facts from | Dataset pages and licence text |

<a id="boreas"></a>

### Boreas

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Driving in Toronto in many conditions; 4 of 121 sequences at night |
| Size | Night part: 72 minutes, 10 frames per second |
| Labels | Unknown |
| Camera | Colour camera |
| Licence | CC BY 4.0 (AWS open data registry) (read 2026-12-30) |
| Access | Public cloud storage |
| Link | <https://www.boreas.utias.utoronto.ca/> |
| Facts from | Dataset page and data registry |

<a id="nuscenes"></a>

### nuScenes

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Urban driving; 11.6% of the 1,000 scenes of 20 s are at night |
| Size | Night part: about 39 minutes |
| Labels | 3D boxes with tracks |
| Camera | Colour cameras |
| Licence | Own terms of use that must be accepted (licence text not read) |
| Access | Open storage bucket; use requires agreeing to the terms |
| Link | <https://www.nuscenes.org/> |
| Facts from | Dataset pages |

<a id="kaist-multispectral"></a>

### KAIST multispectral pedestrian

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Urban driving with a colour and thermal camera pair, day and night |
| Size | Night part: under 79 minutes, 20 frames per second |
| Labels | Pedestrians only |
| Camera | Multispectral (colour and thermal) |
| Licence | Unknown (licence text not read) |
| Access | Google Drive links |
| Link | <https://github.com/SoonminHwang/rgbt-ped-detection> |
| Facts from | Dataset pages |

<a id="culane"></a>

### CULane

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Urban driving in Beijing, some of it at night |
| Size | Frames sampled from 55 hours of video, not continuous |
| Labels | Lane markings |
| Camera | Unknown |
| Licence | Non-commercial (read 2026-12-30) |
| Access | Google Drive links |
| Link | <https://xingangpan.github.io/projects/CULane.html> |
| Facts from | Dataset page |

<a id="once"></a>

### ONCE

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Driving in China, mostly urban |
| Size | 144 hours in total, about 20% at night, released at 2 frames per second |
| Labels | 3D boxes on a part of the data |
| Camera | Unknown |
| Licence | CC BY-NC-SA with extra terms (read 2026-12-30) |
| Access | Google Drive links |
| Link | <https://once-for-auto-driving.github.io/> |
| Facts from | Dataset pages and licence text |

<a id="4seasons"></a>

### 4Seasons

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Driving in central Munich, with night drives |
| Size | 3 night sequences, 30 frames per second |
| Labels | Unknown |
| Camera | Grayscale camera |
| Licence | Unknown (licence text not read) |
| Access | Registration form |
| Link | <https://cvg.cit.tum.de/data/datasets/4seasons-dataset> |
| Facts from | Dataset page |

<a id="oxford-robotcar"></a>

### Oxford RobotCar

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Repeated routes through Oxford, including night drives |
| Size | Unknown |
| Labels | Unknown |
| Camera | Unknown |
| Licence | Not read (licence text not read) |
| Access | Withdrawn until further notice (notice on the dataset site dated 2026-10-22) |
| Link | <https://robotcar-dataset.robots.ox.ac.uk/> |
| Facts from | Notice on the dataset site |

<a id="waymo-open"></a>

### Waymo Open Dataset

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Suburban driving in 20 s segments, a part of them at night |
| Size | Unknown |
| Labels | Object tracks |
| Camera | Unknown |
| Licence | Own licence agreement (licence text not read) |
| Access | Account and licence agreement |
| Link | <https://waymo.com/open/> |
| Facts from | Dataset pages |

<a id="zod"></a>

### Zenseact Open Dataset (ZOD)

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | European driving frames, day and night |
| Size | About 100,000 frames (unverified) |
| Labels | 156 traffic-sign classes among other annotations; sequence and frame ids |
| Camera | One vehicle sensor set |
| Licence | CC BY-SA 4.0 (read 2026-12-30) |
| Access | Download link on request by e-mail; torrents are also offered |
| Link | <https://zod.zenseact.com/download> |
| Facts from | Download and licence pages |

<a id="aimotive-lights-signs"></a>

### aiMotive traffic light and sign

| | |
|---|---|
| Group | Night driving: video and sequences |
| Recorded | Day and night driving |
| Size | About 107 GB |
| Labels | 3D boxes of traffic lights and signs |
| Camera | Unknown |
| Licence | Non-commercial research (read 2026-12-30) |
| Access | The authors state that it is temporarily unavailable |
| Link | <https://github.com/aimotive/aimotive_tl_ts_dataset> |
| Facts from | README |

<a id="tt100k"></a>

### TT100K (Tsinghua-Tencent 100K)

| | |
|---|---|
| Group | Traffic signs in ordinary light |
| Recorded | Chinese traffic signs in street-view panoramas |
| Size | 100,000 panoramas (project page); archive 19.2 GB |
| Labels | Over 100 sign classes with boxes |
| Camera | Street-view vehicle rig |
| Licence | CC BY-NC (project page) (read 2026-12-30) |
| Access | Download from the project page, no login |
| Link | <https://cg.cs.tsinghua.edu.cn/traffic-sign/> |
| Facts from | Project page and server headers |

<a id="lisa-signs"></a>

### LISA Traffic Sign

| | |
|---|---|
| Group | Traffic signs in ordinary light |
| Recorded | US traffic signs from vehicle video |
| Size | Original: 6,610 frames with 7,855 signs (CVonline). A redistributed augmented copy: 414 MB |
| Labels | 47 sign classes; track id in the file name |
| Camera | Vehicle cameras of the University of California San Diego |
| Licence | Augmented copy on Zenodo: CC BY-NC 1.0 (set by the uploader); original terms unknown (read 2026-12-30) |
| Access | The original university page returned HTTP 404 on 2026-12-30; third-party copies only |
| Link | <https://zenodo.org/records/17297772> |
| Facts from | Zenodo record, archive listing, link check |

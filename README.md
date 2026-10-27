> **27 October 2026 — native Run and Debug:** Open [evaluation/SG2_Desktop.code-workspace](evaluation/SG2_Desktop.code-workspace), select the local Python interpreter and press F5. The actual SG2 program displays inputs, output crops, measurements and rejection reasons in an OpenCV desktop window. See [desktop instructions](evaluation/DESKTOP_DEMO.md) and [Jetson setup](evaluation/JETSON_SETUP.txt). On the prepared laptop use SG02_Evaluation.code-workspace in SG-02 (Evaluation). Choose Run without pausing for the presentation, or inspect the debugger pause and press F5 to continue. Private input images and their manifest must be supplied locally.

# SG02 Week 8 face quality and alignment

## Camera recovery extension - 24 October 2026

Open `OPEN_CAMERA_RECOVERY.cmd` for the latest before/after classroom evidence. The Standard processor remains the baseline. The opt-in `classroom-recovery-v1` processor adds alignment before pose gating, contextual/enlarged/CLAHE/rotated landmark retries, bounded exposure gamma, original-pixel safeguards and clearly labeled rejected alignment previews. It also explicitly expands provisional yaw/pitch/roll limits to 60/50/85 degrees; this is not learned calibration or a claim of improved accuracy.

On the same 180 frames and 6,449 original boxes, Standard accepted 1,364 and recovery accepts 2,340: 977 previous rejects pass and one previous accept fails the added geometry checks. All 2,340 accepted tensors and their warp/gamma transformations were verified. The complete current suite has 35 tests (the prior 25 plus 10 recovery checks), all passing. A separate 12-moment tiled-detector pilot has 477 hypotheses versus 427 baseline boxes, with 50 additional candidates and 17 additional candidates passing recovery; these are not labeled true positives and are not pooled with the paired quality counts.

`documentation/SG02_Camera_Recovery_and_Alignment.pdf` and its Markdown explain all rejection reasons, the algorithms and why they are used, additional evaluation answers, experimental limits and data/team dependencies. Aggregate evidence is in `documentation/SG02_Recovery_Results.json` and `SG02_Recovery_Comparison.csv`. The original four PDF guides remain point-in-time Standard/video-baseline evidence; use this supplement for the new profile and current 35-test suite.

Run `RUN_CAMERA_RECOVERY.cmd` to reproduce the paired experiment using the existing complete baseline and the same private video. The real SG02 CLI supports `--camera-recovery` for `serve`/`process`; `evaluation/live_demo.py` supports `--recovery` and optional `--tiled`. Default CLI behavior stays Standard. Tiled detection is a helper for SG01 coordination, not a replacement of another subgroup's implementation. The saved viewer opens no camera.

Similarity alignment corrects roll, position and scale; moderate yaw/pitch are tolerated only if visible landmark geometry and pose checks pass. Hidden features, severe blur, clipping and faces under 32 native pixels are not reconstructed. Gamma is a recorded photometric step in addition to the geometric warp. Real SG03 recognition benefit, manual quality/detection labels, calibrated camera intrinsics, independent-session testing and actual Jetson latency remain pending.


This folder is the separate evaluation copy requested for Week 8. It retains the supplied SG02 algorithm and adds reproducible experiments on the supplied student database, an offline evidence viewer, a live webcam/video demo, a measured backup, a three-process handoff check and an evaluation question guide.

## Start here

Double-click **OPEN_ALL.cmd** to open the result viewers, all four PDF guides, the folder and key source files in VS Code. The environment and pinned YuNet model are already installed on the prepared laptop.

For a fresh GitHub checkout, first run **SETUP.cmd** and privately place the supplied photos under `datasets/Database/` as described in `datasets/README.md`. Then run **RUN_EVALUATION.cmd** to create the saved viewer data. Photos, generated results and the local Python environment are intentionally absent from GitHub. The recorded results below describe the prepared laptop run, not a test automatically executed by cloning this branch.

- **OPEN_VIDEO_RESULTS.cmd** opens the completed sampled classroom-video evidence. **RUN_VIDEO_EVALUATION.cmd** reruns the default 180-frame sample; pass a quoted video path for another location.
- **OPEN_EVALUATION.cmd** opens the saved photo/failure/comparison viewer without rerunning experiments.
- **RUN_EVALUATION.cmd** creates a new timestamped experiment, runs tests and checks IPC. It can take a few minutes. Refresh any viewer already open after completion.
- **RUN_TESTS.cmd** runs the 25 correctness checks and saves a log.
- **RUN_IPC_DEMO.cmd** replays current saved inputs through three separate processes.
- **LIVE_CAMERA.cmd** opens camera 0. Press Q or Escape to close. For another device, run `LIVE_CAMERA.cmd 1`.
- **SETUP.cmd** reinstalls missing dependencies/model when needed. Internet is required for uncached downloads. It does not replace the prepared results.

## What SG02 does

SG01 original BGR frame plus original-coordinate boxes -> exact crops -> size/blur/exposure gates -> five landmarks -> approximate pose/reliability checks -> quality -> similarity alignment -> RGB image and normalized float32 CHW tensor for SG03.

SG02 does not assign identities, track people or decide attendance. Rejected faces retain diagnostic reasons and have no normalized artifacts. The production package remains isolated under `modules/sg2_face_quality/`.

## Current measured evidence

| Check | Result on 24 October 2026 |
|---|---|
| Supplied database | 60 photos; 20 filename person labels; 3 views each |
| Real demo detector | 60 face observations; no no-detection photos |
| Standard quality profile | 16 accepted, 44 rejected |
| Front / Left / Right | 15 / 1 / 0 accepted out of 20 each |
| Severe controls | 20 each blur, dark, bright and small; all 80 expected reasons observed |
| Parameter alternative | Blur cutoff 30 accepted 19, versus 16 at 80 |
| Basic backup | Basic gates plus resize passed 53, without pose or alignment |
| Correctness suite | 25 passed, no skips/errors/failures |
| Separate processes | 60 frames; 16 accepted tensors and emitted warps verified |
| Sampled classroom video | 180 frames; 6449 repeated observations; 1364 accepted by Standard; every accepted tensor verified |
| Laptop camera | Index 0 captured 3 frames at 640 by 480 |

Complete SG02 frame processing averaged 81.9 ms, median 76.8 ms and p95 115.1 ms in this one Windows CPU run with two OpenCV threads. It excludes SG01 detector and SG03 recognition. The experiment includes storage/validation overhead and is not a sustained multi-camera or Jetson FPS result.

These are decisions and correctness checks, not classroom accuracy. Photos and classroom footage have no manual usability or pose-angle labels. The video samples QualityProcessor directly; its quality-call sums exclude detector/decoding/storage and are not comparable to the earlier full per-photo processing time. The first video pass failed on unreadable trailing index entries; the completed run uses a verified endpoint and all 180 planned samples. The 80 controls derive from the same 20 front photos and are not an independent dataset. Pose uses generic five-point geometry and assumed intrinsics; it rejected two filename Front photos on pitch. Thresholds remain provisional.

## Documents and folders

- [Classroom video report](documentation/SG02_Classroom_Video_Report.pdf), [video aggregate results](documentation/SG02_Video_Results.json), and [video comparison CSV](documentation/SG02_Video_Comparison.csv): separate fixed-profile evidence from the supplied busy clip. Video, individual crops/tensors and blank labeling sheet remain local; recordings/extracts are not independent sessions.

- [Aggregate results JSON](documentation/SG02_Results_Summary.json) and [comparison CSV](documentation/SG02_Results_Comparison.csv): measured decisions, controls, latency, configuration, test/process counts and limitations; no student identifiers or face data.
- `documentation/SG02_Week8_Evaluation_Guide.pdf`: rubric mapping, SG02/supporting-subgroup checklist, seven-minute demo, code walkthrough, results and 72 technical questions with answers. Editable Markdown is beside it.
- `documentation/SG02_Algorithms_Explained.pdf`: each algorithm, its purpose, how it works, selection rationale, code location and limitation; focused on SG02.
- `documentation/SG02_Data_and_Readiness_Plan.pdf`: requested extra-data/video needs, collection protocol, four-day plan, GitHub and Jetson evidence gaps.
- `documentation/DATA_AND_READINESS_GAPS.md`: editable data plan.
- `documentation/GITHUB_AND_TEAM_HANDOFF.md`: actual team actions and unfilled meeting template.
- SG06 target checks needed for this module are listed in `documentation/DATA_AND_READINESS_GAPS.md`; no other subgroup implementation is included in this branch update.
- `interfaces/`: V1 schema copies and anonymous worked examples. Canonical schemas remain inside the module.
- `evaluation/results/`: private run manifests, JSONL, CSV, immutable source snapshots, normalized artifacts, previews, logs and summaries.
- `datasets/Database/`: the unchanged supplied student photos. No images are uploaded.
- `SOURCE_PROVENANCE.json`: original source commit and file hashes. Historical PROJECT_RECORD.md entries remain distinct from current SG02 evidence.

## Reproduce from PowerShell

Run from this project folder:

```powershell
.\.venv\Scripts\python.exe evaluation\run_evaluation.py
.\.venv\Scripts\python.exe scripts\verify.py
.\.venv\Scripts\python.exe evaluation\ipc_demo.py
.\.venv\Scripts\python.exe evaluation\live_demo.py --camera 0
.\.venv\Scripts\python.exe evaluation\live_demo.py --video 'C:\path\classroom.mp4'
```

Saved evidence does not need a server. A localhost-only HTTP viewer can also be started with `.\.venv\Scripts\python.exe scripts\serve_results.py`, then opened at http://127.0.0.1:8768/. The Python environment is local to this laptop and must be recreated after moving the project to a different machine.

Each rerun retains a separate result directory. Quotas apply per artifact session; accumulated evaluation runs require disk management. Do not remove an old run while inspecting its linked artifacts.

## Interfaces and real integration status

The adapter performs actual YuNet detection and emits the V1 SG01-compatible schema, but is not the team's SG01 module. SG02 performs actual processing. The downstream fixture validates tensors without implementing SG03 recognition. The 60-frame IPC replay uses archived artifacts and deterministic PUSH/PULL, not a sustained live-lease benchmark.

Authenticated browser review confirmed the private shared repository and live board on 24 October 2026 at main commit 42da6149e46c3b6df822bf87c5d6d0ebc4431376. SG02 production files match that snapshot, and the neighboring V1 schemas match. The SG02 board card was Todo with no assignee when inspected; local evidence and remaining SG03/SG06 dependencies are documented in documentation/GITHUB_AND_TEAM_HANDOFF.md. That initial review made no remote changes. The user subsequently authorized publication of SG02 only to `sg2-face-quality`; the publication record is maintained in PROJECT_RECORD.md. Board assignments and statuses are separate team actions. The local snapshot is not evidence of individual student contributions or physical Jetson readiness.

## Dependencies and provenance

Prepared with Python 3.12.14, NumPy 2.2.6, opencv-python 4.12.0.88, pyzmq 27.1.0 and jsonschema 4.25.1. Root `requirements-lock.txt` records the resolved environment. The small pretrained March 2023 YuNet asset is checksum-verified by `model.py` and carries its packaged MIT notice. No model is trained here.

Official references: [OpenCV YuNet tutorial](https://docs.opencv.org/4.12.0/d0/dd4/tutorial_dnn_face.html), [OpenCV pose computation](https://docs.opencv.org/4.12.0/d5/d1f/calib3d_solvePnP.html), [MediaPipe researched alternative](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker/python).

The local database was supplied by the user; its recording permission and any wider distribution must be handled by the team. `.gitignore` excludes raw images, archives, tensors, generated evidence, runtime and model caches. Follow the shared team's reviewed branch/PR process before publishing source.

## Final dataset and matching check - 24 October 2026

The fixed naming quota is retired at the user's request. The objective is correct enrolled identities with uncertainty left Unknown, measured by correct names, wrong names and coverage separately. The prototype is ready to demonstrate on the laptop; independent-session accuracy and physical Jetson readiness remain unmeasured.

The original database has 60 photos / 20 identities. The user supplied 31 named development labels: 15 match original database names and 16 add enrollment identities, yielding a 36-identity expanded gallery. The remaining nine development observations are displayed as Unnamed 1-9. Later-frame Unnamed numbers are observation aliases, not cross-frame identity links. The user cannot name further evaluation faces; this limitation is recorded and no further labeling is required for this handoff.

Three real models ran: MobileFaceNet, OpenCV SFace and ResNet50 W600K. MobileFaceNet/SFace compare seven preprocessing variants and two scoring rules; ResNet50 compares resize/similarity and two rules (32 settings per gallery). Original-photo leave-one-image-out best correct counts are 29/60, 51/60 and 56/60 respectively, with zero wrong names in those settings; three probes lacked alignment. Other views of the same enrolled person remain in the gallery, so this is not unseen-person accuracy. At fixed starting thresholds, the best original-gallery classroom settings correctly name 0/15, 6/15 and 5/15 enrolled people, respectively, with zero wrong assignments among the 31 named labels in those settings.

Exploratory calibration selects ResNet50 similarity / centroid, threshold 0.20, margin 0.00 from 1,536 trials using the same development labels: 11/15 enrolled people correctly named, four enrolled people Unknown, 16 correctly rejected unenrolled people, zero observed wrong assignments among 31 named labels. Nine Unnamed observations are unscored; 12 emitted names do not mean 12 verified correct. The operating point is review-only and does not replace production defaults. A zero-error development selection is not a future false-match guarantee.

The separate 42-observation later frame has no human identity labels. The expanded gallery emits at most 18 default-setting names or 28 exploratory calibrated candidates; correctness cannot be scored. These counts are not targets or verified attendance. All 46 correctness/regression tests pass. Model weights, recordings, photos, labels, embeddings and per-person predictions stay local.

Open OPEN_CAMERA_RECOVERY.cmd for paired alignment/quality, OPEN_MATCHING_RESULTS.cmd for database comparison and OPEN_IDENTITY_REVIEW.cmd for the saved name review. Read SG02_Camera_Recovery_and_Alignment.pdf for current algorithms, results and evaluation answers. The four older guides remain point-in-time baseline documents. Anonymous details: SG02_Dataset_Check.json, SG02_Matching_Calibration.json and SG02_Matching_Comparison_Summary.json.

On a fresh setup, install the optional matching runtime before RUN_MATCHING_COMPARISON.cmd: `.venv\Scripts\python.exe -m pip install -r requirements-recognition.txt`. The current laptop already has these versions. Model downloads are checksum verified; private review labels/gallery/video are required locally and are excluded from the repository.

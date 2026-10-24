# SG02 Week 8 face quality and alignment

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

# Attendance System — Implementation and Testing Record

> Current evaluation copy prepared 24 October 2026: this checkout contains the supplied SG02 module plus new evaluation tools, not the full historical SG01 to SG05 system. Read [current results](documentation/CURRENT_RESULTS.md), [current README](README.md) and the dated entry at the end. Historical measurements and H drive links below remain point-in-time records and are not new executions here.

**Last updated: 7 October 2026.** Workspace: `H:\CV_Project`.

This is the living record of what we built, which tools and resources we used,
what we tested, what each test showed, and what changed because of it. Future
implementation and testing work must update this file; the maintenance rule is
in [AGENTS.md](AGENTS.md).

**Current position:** SG1–SG5 work independently and together as a research
prototype. The testing app is operational. Dependable classroom recognition and
Jetson deployment remain unverified. Successful interface tests do not establish
recognition accuracy; the strongest recent recognition test still identified
only 52% of intended known-person probes end to end.

## 1. Project inputs and architecture

The user requested isolated modules that also operate together, demo identities
until a real student database is available, live/video testing, an easy UI,
retention of SCRFD while using faster YuNet, and eventual Jetson Orin Nano 8 GB
deployment. The likely classroom camera limit is 1080p.

Project plans were supplied as `AttendanceSystemInstructions.txt`,
`Phase 1 Interface Definition & Mock.txt`, `SG2.txt`, `SG3.txt`, and `SG5.txt`,
originally referenced on `H:\`. They were design inputs, not evidence that an
algorithm, accuracy claim or hardware-speed claim was correct. The current
implementation and verification reports are the evidence; original plan files
are not currently present at those root paths. SG3's fact-check decisions are
preserved in [its decision record](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg3_face_recognition/docs/decisions.md).

| Stage | Job | Main input → output | Current implementation |
|---|---|---|---|
| SG1 | Face detection | Original frame → face boxes, detector scores, immutable frame descriptor | YuNet or SCRFD |
| SG2 | Face quality and alignment | SG1 boxes/original pixels → accept/reject, quality, aligned RGB/tensor descriptors | OpenCV/NumPy, five-point landmarks and approximate pose |
| SG3 | Face recognition | Accepted tensors + enrolled gallery → known ID / UNKNOWN, similarity and appearance vector | MobileFaceNet ONNX, cosine matching, SQLite gallery |
| SG4 | Tracking and identity association | All recognition observations → persistent tracks and confirmed identities | Selectable legacy or observation-based C++ tracker; temporal identity votes |
| SG5 | Attendance | Confirmed, currently observed tracks → attendance rows and evidence | CPU Python policy engine, SQLite and CSV |

Production source is isolated under `modules/sg1_face_detection` through
`modules/sg5_attendance`. `app/` composes the modules; `integration/` tests their
handoffs; `benchmarks/` holds independent research data, evaluators and reports.
SG4 does not detect/recognize faces; SG5 does not run neural models.

Standalone streaming uses versioned JSON and ZeroMQ: SG1→SG2 port **5501**,
SG2→SG3 **5502**, SG3→SG4 **5555**, SG4→SG5 **5556**. PUB/SUB supports live
consumers but can drop messages; PUSH/PULL is used for deterministic process
tests. The app uses validated Python-stage contracts and JSONL stdin/stdout for
native SG4. Frame/tensor files are immutable, leased and bounded; a port alone
does not make files accessible on another machine.

Detector score, SG2 quality, SG3 cosine similarity, SG4 vote confidence and SG5
attendance evidence are different signals. None is interchangeable with a
probability that a student is correctly identified.

## 2. Tools, libraries and resource sources

These are the major tools actually used. Versions below describe the current
Windows development environment, not an installed Jetson environment.

| Tool/resource | Used for | Source/version or evidence |
|---|---|---|
| Python / pip / `.venv` | SG1, SG2, SG3, SG5, server, downloads and tests | Existing Python **3.11.9** install; packages from [PyPI](https://pypi.org/); module requirements remain separate |
| OpenCV | Video/webcam capture, YuNet DNN, ROI statistics, pose, affine alignment, visual test recordings | **4.12.0.88** Python package; [official documentation](https://docs.opencv.org/4.12.0/) |
| NumPy | Native pixel arrays, normalization and vector matching | **2.2.6**; arrays load with `allow_pickle=False` |
| ONNX / ONNX Runtime CPU | Graph inspection/preparation and SCRFD/MobileFaceNet inference | **1.19.0 / 1.30.0**; [ONNX](https://onnx.ai/), [ONNX Runtime](https://onnxruntime.ai/) |
| pyzmq / JSON Schema | Independent process communication and contract validation | **27.1.0 / jsonschema 4.25.1**; [ZeroMQ](https://zeromq.org/) and [JSON Schema](https://json-schema.org/) |
| C++17 / Eigen | SG4 Kalman matrices and tracking core | Eigen **3.4.0** from its official GitLab release |
| nlohmann/json / libzmq / cppzmq | Native SG4 JSON and transport | **3.12.0 / 4.3.5 / 4.11.0**, official release archives with pinned SHA-256 |
| CMake / Ninja / w64devkit GCC | Windows native builds and C++ checks | **CMake 3.31.6**, **Ninja 1.11.1.4**, portable w64devkit **2.4.0**; source URLs/hashes in [CMake configuration](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg4_tracking/CMakeLists.txt) and [Windows build script](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg4_tracking/scripts/build_windows.ps1) |
| SQLite / Python standard library | Galleries, atomic attendance persistence, CSV, HTTP server and helper scripts | [SQLite](https://www.sqlite.org/); SG5 uses WAL/transactions and one writer lease |
| React / React DOM / Vite | Attendance Studio UI | **19.1.1 / 19.1.1 / 6.4.3**; [package lock](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/app/frontend/package-lock.json); current Node **24.18.0**, npm **11.16.0** |
| Python unittest / CTest / custom harnesses | Unit, real-model, native, IPC, replay, fault and load tests | `tests/` in each module, plus `integration/` and `benchmarks/tests/` |
| TrackEval | HOTA, MOTA, IDF1, switches and fragmentation | [Official implementation](https://github.com/JonathonLuiten/TrackEval), commit `12c8791b303e0a0b50f753af204249e622d0281a`; MIT notice retained |
| SciPy / pycocotools / tabulate | Benchmark helpers, pedestrian-mask decoding and report formatting | **1.15.3 / 2.0.11 / 0.9.0**; benchmark-only requirements |
| SHA-256 / bounded archive handling | Source fingerprints, reproducibility and dataset integrity | Model/source manifests; [validated ZIP extractor](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/benchmarks/extract_dataset_zip.py) rejects traversal, links, Windows devices/streams and excessive size |
| Codex, PowerShell and in-app browser automation | Building/editing, official-source checks, downloads and rendered UI verification | Local commands and browser interaction; screenshots kept outside source tree |
| Built-in ImageGen | Initial app visual concept | [Design brief](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/app/design/design.md), `app/design/concept.png`; working controls are React/CSS |
| TensorRT / NVIDIA `trtexec` | Prepared deployment build plans | [NVIDIA documentation](https://docs.nvidia.com/deeplearning/tensorrt/latest/performance/benchmarking.html); **dry-run preparation only, no target engine/inference verified** |

We used pretrained ONNX models. We did **not** train a new face detector or
recognizer from scratch, or claim that PyTorch/TensorRT conversion improved
accuracy. The InsightFace Python library itself is not required by our adapters.

## 3. What implements each stage

### SG1 — Detection

**Implementation:** Python/OpenCV YuNet and a separate ONNX Runtime SCRFD adapter.
Both map detections back to original pixels, apply thresholding/NMS and preserve
the original frame for downstream processing. Empty frames are emitted too.
Mock boxes, offline replay, tiling, evaluation and profiling tools are separate
from real model inference.

**Model sources:** pinned OpenCV Zoo
[YuNet March 2023 ONNX](https://media.githubusercontent.com/media/opencv/opencv_zoo/f12e12798e8314f7c074a6656816c048dcc95b7a/models/face_detection_yunet/face_detection_yunet_2023mar.onnx)
and InsightFace [v0.7 `buffalo_m`](https://github.com/deepinsight/insightface/releases/tag/v0.7),
member `buffalo_m/det_2.5g.onnx`. SCRFD output-shape annotations were repaired for
dynamic sizes; neural weights were unchanged. Hashes and download logic:
[SG1 model source](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg1_face_detection/sg1_face_detection/model.py).

**Current choices:** standalone SG1 defaults to SCRFD; the app defaults to
**YuNet 640** and offers **YuNet classroom 960** and **SCRFD-2.5G**. The width
setting is a limit, not a promise that every source is resized to that width.
SCRFD retains its 1920-pixel long-side cap. Optional tiling/refinement is available
but is not enabled by default.

**Changes caused by tests:** replaced the initial standalone YuNet default with
SCRFD after specific false-positive/missed-face probes; retained YuNet for CPU
speed; added one 640-pixel SCRFD fallback when the main pass finds no faces;
added the selectable 960 YuNet profile using WIDER development results.

**Limits:** tiny/occluded faces, false detections and printed faces remain possible.
Detection alone cannot establish identity or physical attendance. Real TensorRT
conversion/runtime and target throughput are pending in the
[SG1 Jetson checklist](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg1_face_detection/docs/JETSON_DEPLOYMENT_TODO.md).

### SG2 — Quality, alignment and preprocessing

**Implementation:** original-pixel ROI extraction; minimum size; Laplacian blur;
gray intensity/extreme exposure fractions; five YuNet landmarks; OpenCV SQPnP
with generic 3D face geometry; quality score and five-point similarity alignment.
It owns a separately pinned copy of the same OpenCV YuNet asset, so it does not
import SG1. Accepted output is **112×112 RGB** plus **float32 RGB CHW**, normalized
as `(pixel − 127.5) / 127.5`; rejected observations retain reasons and boxes.

**Current baseline:** width AND height ≥32 original pixels; Laplacian variance
≥80; mean gray 45–210; yaw/pitch/roll limits 45°/35°/30°; minimum combined quality
0.45. Defaults/configuration: [SG2 guide](modules/sg2_face_quality/README.md).
These are provisional gates, not universally validated suitability thresholds.

**6 October camera-gating fix:** the app now offers Standard (blur cutoff 80)
and Camera tolerant (30), with frozen/reported per-session SG2 configuration.
Standalone SG2, photo import and old saved sessions retain Standard. Only the
hard blur gate changes; scoring, other quality gates and recognition thresholds
remain. The lower cutoff is a provisional camera option, not classroom calibration.
Numeric blur/match diagnostics and an explicit all-rejected warning were added.
R14 records the failure, paired JPEG diagnostic and later user-operated live run.

**Changes caused by tests:** blur measurement now downsamples only ROIs larger
than 256px on their long side, fixing rejection of high-resolution reference
portraits while retaining native size/exposure/alignment evidence. The earlier
heavy validation consumer required explicit archived artifacts; later real SG3
integration passed actual two-second live leases.

**Limits:** generic pose and assumed intrinsics require real camera calibration.
No dedicated mask/occlusion classifier is implemented. Accepted faces can still
fail recognition. [Quality verification](modules/sg2_face_quality/docs/verification.md).

### SG3 — Recognition and enrollment

**Implementation:** InsightFace **MobileFaceNet `w600k_mbf.onnx`** from the
[v0.7 `buffalo_sc` pack](https://github.com/deepinsight/insightface/releases/tag/v0.7),
run on ONNX Runtime CPU. It consumes SG2's 112×112 normalized RGB input, batches
eligible faces and produces unit **512-value embeddings**. Model/preprocessing
fingerprints prevent incompatible gallery use.

SQLite stores explicitly labeled references. Normalized per-person centroids
are matched by exact vectorized cosine similarity. Default similarity ≥**0.65**
and best-versus-second-person margin ≥**0.08** are unchanged. Completed nonmatches
are `UNKNOWN`; rejected, unavailable or skipped inputs have null identity.
Their boxes still reach SG4. Unknown people are never enrolled automatically.

The ONNX model already existed; only batch annotations were corrected, with graph
nodes/weights and numerical batch equivalence checked. No PyTorch re-export was
needed. [Model/source hashes](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg3_face_recognition/sg3_recognition/model.py).

**Changes caused by tests:** corrected PUSH/PULL binding roles; replaced expensive
dense-vector schema validation with bounded numeric/vector checks, eliminating
six observed tensor expiries in the final street run. The app now recommends
3–5 distinct enrollment views and rejects exact copied files within each student.

**Not adopted:** an enrollment-view-plus-centroid matching experiment improved
calibration recall by only two probes; production matching was retained.
Stronger models and threshold changes await representative calibration/test data.
[Recognition verification](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg3_face_recognition/docs/verification.md).

**6 October recognition investigation:** two supplied files successfully enrolled
one identity but decoded to the same photo. A failing camera session skipped all
166 detections because SG2 rejected blur; SG3 had never attempted matching.
Permitting the saved JPEG through the camera quality profile yielded cosine
0.7426 against the unchanged 0.65 threshold. Later live operation produced 292
known observations and one SG5 Present row. This resolves the demonstrated gating
blockage, not the broader held-out recognition accuracy limitation. See R14.

### SG4 — Tracking and identity association

**6 October update:** new app sessions default to the **Observation tracker**;
the previous **Legacy tracker** remains selectable and independently runnable.
Standalone default configuration and saved sessions without a tracker field keep
legacy behavior. Original sources/config/binary fingerprints are preserved in
[the snapshot](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg4_tracking/comparison/legacy_2026_10_06/manifest.json).

The new mode adds face-size-aware localization/size noise independent of SG2
recognition quality; fresh/lost matching passes; bounded last-observation recovery
and direction costs; filter restoration plus at most eight virtual corrections
after gaps; actual detected boxes for live overlays. Virtual corrections add no
hits/votes/attendance. Its profile permits 60 missing frames / 3 seconds and
three tentative misses; positive identity evidence expires after 1.5 seconds.
Wire schemas, recognition thresholds and SG5 policy remain unchanged. See
[the dated comparison](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/sg4_stability_2026-10-06.md) and
[alternative source](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg4_tracking/src/observation.cpp).

**Implementation:** our CPU-only C++17/Eigen tracker, using an eight-state
constant-velocity Kalman filter for box center/size/velocities, capture-time
updates, Joseph-form covariance correction, Mahalanobis gating, Hungarian
assignment, IoU, optional appearance and recognition disagreement costs.
The [Deep SORT paper](https://arxiv.org/abs/1703.07402) supports combining motion
and appearance; we do not claim to reproduce the full Deep SORT implementation.

Tentative/confirmed/lost/expired lifecycles, bounded quality-weighted identity
votes and unique student ownership are implemented. Default identity voting
requires quality ≥0.5, similarity ≥0.65, five supporting votes, sufficient weight
and 80% support. Geometry needs three observations. Predicted/lost tracks have
`observed=false`; they are not new attendance evidence.

**Changes caused by tests:** strong motion-compatible appearance can recover
disjoint boxes after occlusion and during low-FPS initialization; unobserved
tracks yield full-capacity slots to new detections; appearance is normalized once
per frame; queues are bounded to 16 messages per peer. MOT/KITTI testing led to
box-height-aware initial/process/measurement covariance above a 64px reference.

**Limits:** no persistent reidentification after an expired track; strong
acceleration can fragment this constant-velocity model; body-box benchmarks do
not establish classroom face-tracking accuracy. Cached identity confidence is
vote agreement. [Algorithm/configuration](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg4_tracking/docs/design.md),
[four-stage audit](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/deployment_readiness.md).

### SG5 — Attendance

**Implementation:** independent CPU Python engine consuming the exact SG4 v1
contract; no OpenCV, NumPy, ONNX or upstream module imports. SQLite transactions
persist session/checkpoint/attendance/track evidence; WAL supports UI readers;
writer leases, explicit resume and idempotent duplicate handling protect records.
CSV export escapes formula-like names/IDs.

Default Present policy: **60 consecutive eligible observations AND ≥3 seconds**,
with current observation, established track, confirmed roster identity and SG4
confidence ≥**0.80**. Gaps/lost/pending/weak observations reset the current streak.
Track fragments merge into one student row; each frame counts at most once per
student; upstream cumulative `frames_seen` is not added as new evidence.

**Changes caused by tests:** transaction/restart/bounds checks and Windows atomic
status-file retry handling; bounded unknown history; explicit distinction between
Not yet confirmed during a run and Absent after finalization.

**Limits:** Absent means insufficient camera evidence, not proof of physical
absence. SG4 v1 does not expose fresh recognition on every frame, so SG5 counts
confirmed track observations, including cached identity. The new Observation
tracker bounds positive-identity staleness to 1.5 seconds; preserved legacy
behavior lacks this timeout. Neither proves every cached observation is correct.
[SG5 guide](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg5_attendance/README.md),
[verification](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/sg5_verification.md).

## 4. App and camera work

Attendance Studio is a separate local Python server and React UI. It supports
demo/video/webcam sources, a student-photo root (`student-ID/*.jpg`), optional
CSV names, explicit Import photos, named boxes, Present/waiting/quality views,
stage totals, attendance filters/evidence, expected-face counts, saved snapshots,
CSV and bounded diagnostic reports. Session roster, gallery, policy and detector
settings are frozen. Failed imports leave the previous active gallery intact.

The external webcam worked in Windows Camera but its Media Foundation path
stalled in the app. DirectShow delivered 1920×1080. Resolution changes reverted
the device to slow YUY2, so MJPG is reapplied after setting dimensions. Auto now
uses DirectShow on Windows; users can select another driver/index and Check camera.
Start timeouts, brief empty-read retries and Stop/release handling are bounded.

**Actual physical-camera result:** 716 frames through all five stages, 1920×1080,
camera index 1/DSHOW/MJPG, no processing error, about 9.16 processing FPS and 697
capture skips. No faces were visible, so this verified camera acquisition and
negative attendance, not positive recognition. Evidence:
[before](H:/CV_Project/integration/output/camera_backend_probe/before.json),
[format negotiation](H:/CV_Project/integration/output/camera_backend_probe/format_order.json),
[after](H:/CV_Project/integration/output/camera_backend_probe/after.json).

The app binds to localhost. It is a classroom testing prototype, not a public
hosted service. [App instructions](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/app/README.md),
[launcher](<H:/CV_Project/Start Attendance App.cmd>).

## 5. Testing resources: what we obtained, did and learned

### R01 — OpenCV portrait, synthetic fixtures and crowded-image sample

**Source:** OpenCV [sample portrait](https://raw.githubusercontent.com/opencv/opencv/4.12.0/samples/data/lena.jpg)
and OpenCV's `largest_selfie.jpg` example. The portrait was explicitly assigned
demo IDs (`DEMO-001` in early module tests; `DEMO001` in the app), never treated
as a real student. Source hashes are in
[sample provenance](H:/CV_Project/modules/sg1_face_detection/output/samples/sources.json).

**Tests/results:** 45-frame repeated two-face detection/quality/recognition demo;
23-face multi-scale proxy plus empty frame; crowded-image smoke check. Initial
proxy AP50=1.0 and local mAP50:.95≈0.727 at a low 0.05 threshold with 80 false
positives; crowded smoke produced 156 boxes. These are artificial/proxy results,
not classroom accuracy. Repeated same-person boxes also verified SG4's unique
identity ownership. Synthetic boxes/signatures isolate tracking/policy behavior.

**Retired for future testing — 6 October 2026:** the user rejected the
Amina/prepared single-portrait demo, including the equivalent Lena fixture.
Historical results above and in R13 remain recorded, but this fixture must not
be rerun as a test. Future real-model tests should use user camera/video data or
representative labeled datasets; synthetic geometry controls remain separate.

### R02 — Room webcam and Pexels classroom clip

**Obtained:** user-connected room webcam; cottonbro studio's
[People Studying Together](https://www.pexels.com/video/people-studying-together-6209575/)
under the [Pexels license](https://www.pexels.com/license/). Download: 457 frames,
18.28 seconds, 4096×2160; a 640px-wide copy was prepared with transformation hashes.

**Tests/results:** SG1 plus separate validating consumer passed 300 webcam
frames and both 457-frame video runs. Processing throughput: room webcam 26.72
FPS, original 4K clip 3.55 FPS, smaller copy 39.87 FPS offline. Original pixels,
ordered messages, boxes, leases and cleanup passed. The room webcam produced one
box per frame. Video counts differed by resolution; there were no independent
box labels. This established capture/handoff and resolution cost, not identity
accuracy. [Report](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg1_face_detection/docs/live_testing.md).

### R03 — User-provided classroom and street recordings

**Source:** local `C:\Users\hamza\Downloads\ClassTestVideo`; originals were not
modified. First pair: `15861388_2160_3840_30fps.mp4` (257 classroom frames; prepared
aspect-preserving 1080×1920 copy) and `18672144-hd_1080_1920_30fps.mp4` (573 street
frames). New pair: `17418628-hd_1920_1080_60fps - Trim.mp4` (640 frames) and
`17422380-hd_1920_1080_60fps.mp4` (924 frames). The new pair are street scenes.

**Tests/results:** all initial 830 and new 1,564 SG1 frame handoffs passed.
Initial YuNet review found a back-of-head false positive and a small visible-face
miss; 640px tiling retained both defects and cost about 2.6–2.7× inference on the
sampled frames. SCRFD passed 18/20 selected review regions versus YuNet 13/20,
repairing those two earlier probes; remaining masked/tiny misses and one local
regression were recorded. New full-video CPU throughput was about 4.3–4.5 FPS
with recording/IPC, below source playback. These clips had no full box/track
annotations, so counts and spot checks were not global accuracy scores.

**Effect:** introduced SCRFD while keeping YuNet, and exposed SG2 camera-detail
limits. On 257 classroom frames only **10/5,283** observations passed SG2;
**5,176** triggered the native 32px size gate. Reports:
[initial videos](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg1_face_detection/docs/user_video_testing_2026-10-04.md),
[upgrade](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg1_face_detection/docs/detector_upgrade_2026-10-04.md),
[SG2](modules/sg2_face_quality/docs/verification.md).

### R04 — SCface public examples

**Obtained:** **32 original images of ONE person**, comprising one frontal
enrollment reference and 31 distinct probes. This is one subject's public sample,
not a full multi-person dataset. The full database is free for qualifying
research requests but requires institutional letterhead and a release agreement
signed by a full-time staff member. We did not send that request/sign an
agreement or obtain the full database. [Author's access procedure](https://www.scface.org/).

**Tests/results:** native images plus 21 synthetic 1080p canvases; the evaluated
probe/scale cases total 52. SCRFD image-hit coverage improved **43/52→52/52** after
the large-face fallback; YuNet found faces in 44/52. The revised blur calculation
accepted the high-resolution reference and increased YuNet quality acceptance
**20→24**. These are image-hit counts, not box precision/recall.

**Recognition finding:** all 15 visible-light surveillance probes remained
unrecognized at the current threshold. Six accepted held-out camera 3–5 probes
all failed SG3 matching. Close-up pose probes performed better. There were no
unknown subjects to estimate false identification. One-person threshold tuning
would not establish a dependable classroom operating point.

**Effect:** directly prompted the SG1 fallback and SG2 blur-scale improvement;
demonstrated the remaining surveillance recognition weakness. A full-data
adapter now separates enrollment/calibration/held-out cameras and retains quality
failures. [Results](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/benchmarks/RESULTS.md),
[source hashes](H:/CV_Project/benchmarks/data/sources.json),
[adapter workflow](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/benchmarks/README.md).

### R05 — Kaggle FER2013

**Obtained:** [Msambare's FER2013 archive](https://www.kaggle.com/datasets/msambare/fer2013).
Used 490 unique native 48×48 test images: seeded 70 per expression class. Its
metadata records database/content licenses; it was not assumed to be CC0.

**Tests/results:** both detectors and real SG2/SG3; YuNet image hits 390, quality
accepts 339; SCRFD image hits 434, accepts 312. Every accepted crop reached SG3
and was UNKNOWN against the one-subject gallery. Expression labels are not
identity labels. This exercised expression/quality/unknown paths, not student
recognition accuracy or a verified human false-acceptance rate.
[Results](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/benchmarks/RESULTS.md),
[metadata](H:/CV_Project/benchmarks/data/fer_metadata.json).

### R06 — MOT16/MOT20 and TrackEval

**Obtained:** official [MOT16](https://motchallenge.net/data/MOT16/) and
[MOT20](https://motchallenge.net/data/MOT20/) label archives, metadata and supplied
public detections, plus pinned official TrackEval. These runs replayed pedestrian
boxes; raw video face detection and SG3 recognition were not measured.

**Tests:** six selected training-sequence windows, divided into development and
held-out windows. Oracle annotated boxes, seeded jitter/size noise with staggered
eight-frame gaps, and supplied public detections were compared. Ground-truth IDs
score outputs/select reproducible faults; they never enter SG4 identity/appearance
inputs. Lost predictions are excluded from observed-detection scores. Metrics:
HOTA/MOTA/IDF1, switches/fragmentation, prediction availability and center error.

| Noisy tracking window | Role | IDF1 before → after | ID switches before → after |
|---|---|---:|---:|
| MOT16-09, 1–525 | Development | 20.7%→89.7% | 1,855→20 |
| MOT20-01, 1–429 | Development | 51.3%→91.4% | 2,576→25 |
| MOT16-05, 1–837 | Held out | 33.0%→75.7% | 1,523→143 |
| MOT16-11, 301–600 | Held out | 11.2%→89.7% | 1,052→9 |
| MOT20-03, 501–800 | Held out | 92.1%→95.1% | 123→5 |
| MOT20-05, 1501–1680 | Held out/crowded | 82.6%→95.9% | 1,560→14 |

**Effect/result:** box-height-aware covariance reduced selected held-out noisy
switches **4,258→171**. Public-detection MOT16 IDF1 also improved; crowded MOT20
public-detection recall remained weak. Prediction availability improved, but one
window's conditional center error worsened. These are local body-geometry subset
results, not leaderboard scores or face-tracking accuracy.
[Full result/limits](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/benchmarks/RESULTS.md),
[before](H:/CV_Project/benchmarks/output/baseline/tracking/report.json),
[after](H:/CV_Project/benchmarks/output/improved/tracking/report.json).

### R07 — KITTI MOTS

**Obtained:** [author's annotations](https://www.vision.rwth-aachen.de/page/mots)
for complete sequences 0002, 0013, 0016 and 0019. Pedestrian masks were decoded
with pycocotools and converted to tight boxes at 10Hz. CC BY-NC-SA 3.0 retained.

**Tests/results:** oracle and perturbed/gapped geometry, before/after SG4;
sequence 0016 noisy switches **422→211**, IDF1 **55.4%→76.3%**. Null-identity
controls reached SG5 without attendance marks. This supported the scale-aware
tracking change across another source; it is not an official segmentation/MOTS
score or face-recognition test.
[Report](H:/CV_Project/benchmarks/output/external_motion/report.json).

### R08 — MathWorks ball example

**Obtained:** Bassam Jalgha's
[Kalman Filter demo for Ball Tracking](https://www.mathworks.com/matlabcentral/fileexchange/42257-kalman-filter-demo-for-ball-tracking),
with the archive's BSD-style notice. It is a **falling paper ball**, different
from the suggested rolling green ball behind a box.

**Tests/results:** actual 46-frame clip; eight automatically detected visible
foreground-centroid proxies; baseline/improved SG4 and null-identity SG5 control.
Both tracker versions produced six proxy ID switches and proxy IDF1 25%; SG5
marked nobody. **Continuity failed on this accelerating target.** No manual
ground truth existed, so hidden-position accuracy was not established. This
documented a remaining constant-velocity limitation rather than an improvement.
[Report](H:/CV_Project/benchmarks/output/external_motion/report.json).

### R09 — WIDER FACE

**Obtained:** full validation images ZIP and split annotations from the
[CUHK-CSE release](https://huggingface.co/datasets/CUHK-CSE/wider_face).
The release card records CC BY-NC-ND 4.0; images remain in the original archive.

**Tests:** seed 20261004, event-stratified 244 development images/2,389 valid faces
and 488 held-out images/3,719 valid faces. Source pixels capped to 1920×1080
without source upscaling; confidence-ranked one-to-one IoU≥0.5 matching, invalid
box ignores, missed-face denominators, small/large/pose/occlusion buckets and
2,000 paired image-cluster bootstrap resamples. Development compared YuNet
640/960/1280 and SCRFD; the 960 profile was chosen before held-out scoring.

| Held-out detector | Precision | All-face recall | Small-face recall, square-root area <32px |
|---|---:|---:|---:|
| YuNet 640 | 86.3% | 50.0% | 28.8% |
| YuNet 960 | 87.4% | 60.1% | 43.4% |
| SCRFD | 96.0% | 63.8% | 47.8% |

**Effect/limits:** added YuNet 960 to the app; small-face gain interval was
+11.3 to +18.6 percentage points, but heavy-occlusion recall was only 22.1% for
960. These are local subset metrics, not official WIDER easy/medium/hard AP.
[Protocol/results](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/benchmarks/FACE_DATASET_RESULTS.md),
[held-out JSON](H:/CV_Project/benchmarks/output/wider_heldout/report.json).

### R10 — LFW

**Obtained:** raw `lfw.tgz` via the Figshare mirror specified by the
[official scikit-learn loader](https://github.com/scikit-learn/scikit-learn/blob/main/sklearn/datasets/_lfw.py),
verified against its published SHA-256. Open access does not make photos public
domain. Used **1,100 photographs**, not the entire archive for scoring.

**Tests:** real SG1/SG2/MobileFaceNet/SG3; 100 known people with three enrollment
candidates and five separate probes each, plus 300 independent unknown people.
Calibration and held-out subjects/galleries are disjoint. Each half has 50
intended known people, 250 known probes and 150 unknown-person probes. Detection,
quality and enrollment failures stay in end-to-end denominators; central-face
ambiguity and exact duplicate bytes are checked.

**Held-out result:** one requested reference enrolled 41/50 people and recognized
55/250 known probes (**22%**); three references enrolled 49/50 and recognized
130/250 (**52%**). Both had zero observed wrong known matches and zero false
accepts among 150 unknown-person probes. Zero in this sample has a one-sided
95% upper bound of about 1.98%; it is not a production false-match guarantee.
Pretraining identity overlap was not audited.

**Effect:** app recommends distinct multiple views and reports students with fewer
than three accepted photos. A calibration-only view-plus-centroid experiment
improved 55.6%→56.4% (two probes) and was **not adopted**. Thresholds were retained.
This local open-set protocol is not official 6,000-pair LFW verification.
[Results](H:/CV_Project/benchmarks/output/lfw/report.json),
[experiment](H:/CV_Project/benchmarks/output/lfw/template_calibration.json).

### R11 — Kaggle attendance datasets

**Downloaded/used:**
[msriram10/face-recognition-attendance](https://www.kaggle.com/datasets/msriram10/face-recognition-attendance),
450 procedurally drawn avatars across 30 synthetic labels with simulated logs.
The catalog states Apache 2.0 while archive/description state CC0; the conflict
is recorded. These are not real student portraits.

**Tests/results:** all 450 images through all five real stages with YuNet 640 and
960, using a separate LFW human gallery: **900 pipeline frame invocations**;
320 detections and 261 quality accepts per run; zero real-person matches and
zero Present marks. Simulated confidence/attendance logs were not input evidence.
This verifies negative/interface behavior, not human recognition accuracy.
[Report](H:/CV_Project/benchmarks/output/kaggle_avatars/report.json).

**Downloaded but excluded from inference:**
[huzaifa10/face-recognition-attendance-system-using-svm](https://www.kaggle.com/datasets/huzaifa10/face-recognition-attendance-system-using-svm).
It contained Python/model/pickle files rather than auditable JPEGs/box labels;
code and pickles were not executed/deserialized. VGG dataset metadata were also
inspected; model files were not adopted. A real-student Smart Attendance listing
with unclear licensing was not used. This avoided representing a promising
description as an actual usable accuracy benchmark.
[Downloaded metadata](H:/CV_Project/benchmarks/data/kaggle_svm_metadata.json),
[VGG metadata](H:/CV_Project/benchmarks/data/kaggle_vgg_metadata.json).

### R12 — Roboflow classroom COCO export

**Obtained:** Dataset Siswa SMK,
[Face recognition in classroom v10](https://universe.roboflow.com/dataset-siswa-smk/face-recognition-in-classroom/dataset/10),
CC BY 4.0. User completed sign-in and authorized terms; stalled browser export
was completed via the official dataset API using existing account access.
Temporary credentials were deleted; none are in the project record/reports.
Verified ZIP: 34,671,251 bytes, with source/hash/author notices preserved.

**Scope:** 207 exported images: 162 augmented training, 30 validation and 15 test;
40 annotated subject classes plus an unused parent category. Labels were
spot-checked visually as face boxes. Test had 563 labeled faces; validation had
1,074. One exact/source image overlapped test/validation, and six validation
sources occurred in training. A separate test excluded cross-split source-name
or exact-byte overlap, leaving **14 images/527 faces**. No settings were tuned
on these classroom results; subject class names did not become app identities.

| Detector, test excluding shared sources | Precision | Detection recall | Local AP@0.5 |
|---|---:|---:|---:|
| YuNet 640 | 77.2% | 78.6% | 72.0% |
| YuNet 960 | 80.3% | 84.3% | 81.9% |
| SCRFD | 91.8% | 95.8% | 91.8% |

**Other runs:** declared test recalls 79.0%/84.9%/96.1%; validation
82.7%/88.9%/96.5% respectively. CPU medians on the separate test were about
19/44/66ms per detector pass. These native source frames are 1280×720; only
185/527 labeled test boxes were ≥32px on both axes. Shared camera/subjects and
nearby captured frames limit independence/generalization. Detection scores do
not establish classroom recognition or tracking accuracy.

**Effect:** confirms SCRFD's stronger coverage and the useful YuNet 960 option;
records split leakage and back-row pixel limits. No frame hit the 256-face cap.
[Source/hash](H:/CV_Project/benchmarks/data/roboflow_classroom_source.json),
[separate test](H:/CV_Project/benchmarks/output/classroom_v10_test_clean/report.json),
[declared test](H:/CV_Project/benchmarks/output/classroom_v10_test/report.json),
[validation](H:/CV_Project/benchmarks/output/classroom_v10_valid/report.json).

### R13 — OC-SORT algorithm reference and 6 October tracking controls

**Source inspected:** [CVPR 2023 OC-SORT paper](https://openaccess.thecvf.com/content/CVPR2023/html/Cao_Observation-Centric_SORT_Rethinking_SORT_for_Robust_Multi-Object_Tracking_CVPR_2023_paper.html)
and [official repository](https://github.com/noahcao/OC_SORT). Last-observation
recovery/re-update ideas informed our own alternative C++ mode. No OC-SORT model,
Python library or upstream implementation was installed/copied; this is not a
full reproduction. Existing Eigen/JSON/ZeroMQ dependencies remain.

**Tests/results:** two saved camera logs (805 frames) replayed as geometry proxies;
the all-skipped 283-frame session had 77 IDs with its historical binary, 8 with
current legacy and 7 with Observation. Current largest-box ID changes 10→8;
522-frame proxy unchanged at one change. These lack labeled identity ground truth.
The display follows detector boxes exactly in the alternative.

32×240 stationary-jitter controls covering four quality levels: legacy 1,732
ID changes versus Observation zero, one track per seed. Both pass separate
32×240 crossing controls: 44,916 scored observations, zero switches/wrong or
missing confirmations; 556 ambiguous observations excluded. Ideal signatures
are not real biometrics. The earlier all-zero-quality jitter run passed both
profiles; adding quality variation exposed the legacy coupling defect.

Reused four frozen noisy MOT held-out windows: switches **171→66** overall, but
MOT20-05 **14→21**, and IDF1 decreased on three windows. This mixed result is
retained; settings were not retuned on these held-out results. A 70-frame
recognition-dropout control marks Present with legacy cached identity and stays
unmarked with the alternative's timeout, under identical SG5 defaults. This is
a conservative policy difference, not proof that someone physically left.

Seven real five-stage video cases pass **580 frames**, using a separate public
Lena gallery and the first 60 frames of each available user street video. New
mode soak: 3,000 frames /30 faces /512-value embeddings, stable IDs and 128KiB
RSS growth after warmup. Final suites: **44 C++ cases, 6 SG4 IPC, 35 SG5 and
39 app tests**, all passed. The production UI passes desktop/mobile profile
switching, named Present demo and console checks; startup preview 404s fixed.

**Failed fresh webcam attempt:** index 1 /DirectShow /1080p did not open;
**zero frames**, no live tracking pass. Source feeds with blur/exposure problems
or distant false boxes still require camera/detector attention. Initial portable
compiler PATH and two new test-fixture API errors were corrected before final
checks. [Complete results, commands and evidence](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/sg4_stability_2026-10-06.md).

### R14 — User-supplied enrollment and room-camera recognition blockage

**Source/access:** two locally supplied enrollment files, one saved camera JPEG
from the user's failed session, 20 newly captured diagnostic frames, and a later
user-operated live run. No download, new license/access condition, recognizer
weights or external library change. Files in the former demo source folder now
contain the user's enrollment; no retired Amina/Lena fixture was run or recreated.
Two enrollment files decode to identical pixels: **one distinct view**.

**Failure/fix:** original 166 frames /166 detections were all blur-rejected by
SG2 at cutoff 80, so SG3 skipped everything. The first raw-frame sample measured
50.4. A paired saved-JPEG test measured 38.01: Standard rejected, Camera tolerant
(30) accepted with quality 0.669 and known cosine 0.7426. Model/matching thresholds
stay 0.65/0.08; lowering recognition thresholds was unnecessary. Heavy Gaussian
blur (variance 2.11) remains rejected; empty input produces no detections.

**Test scope/results:** five fixed inputs plus 20 fresh camera frames, evaluated
under two profiles (**50 input/profile evaluations**, not people). Fresh frames
had zero detected faces and provide acquisition evidence only. Later user-operated
live session: **377 frames /439 detections /365 quality accepts /74 rejects**;
SG3 **292 known /73 unknown /74 skipped**, SG5 **one Present**. One enrolled identity;
other face observations have no independent labels. This is a new capture, not a
controlled replay of the failing 166 frames. Actual camera index 0/DirectShow
supplied 1280×720/YUY2 despite requested 1080p. Reason counts overlap.

**Tools/verification:** existing Python/OpenCV/ONNX Runtime CPU, native SG4 and
SG5; new app quality-profile adapter, frozen settings and numeric diagnostics.
Selected app suites passed **42 checks** (four new); Vite build passed. Existing
Playwright/installed Chrome verified real stopped-session readings and profile
selection at desktop/mobile sizes with zero console errors/warnings. Initial QA
attempts failed from concurrent user capture, initialization timing and a hidden
option locator; corrected harness passed. No retired portrait-based module test
or enrollment-duplicate fixture was rerun.

[Complete investigation/code/QA evidence](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/recognition_quality_2026-10-06.md),
[numeric gate report](H:/CV_Project/integration/output/recognition_quality_2026_10_06/report.json),
[anonymous live summary](H:/CV_Project/integration/output/recognition_quality_2026_10_06/user_live_session.json).
Enrollment self-checks and repeated live observations do not measure independent
classroom accuracy. Cutoff 30 needs representative known/unknown classroom
validation; clearer focus/light and distinct enrollment views remain useful.
No Jetson run occurred. The server was restarted with Camera tolerant selected
and remains available for the user's testing.

## 6. Other test families and concise outcomes

Dataset tests above and the checks below cover different claims. Historical
counts are snapshots, overlap with later suites, and must **not be added** as
independent successful tests. This document was compiled from existing evidence;
creating it did not rerun model, hardware or performance tests.

| Test family / milestone | What was checked | Recorded result and practical meaning | Evidence |
|---|---|---|---|
| Initial SG1 suite and packaging | Real localization, empty/dim/blurred inputs, coordinates, NMS/tiling, schemas, storage/leases/quotas, metrics, IPC, wheel assets | 30 tests passed; real 45-frame demo passed; later suites expanded it | [Initial SG1 verification](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg1_face_detection/docs/verification.md) |
| SG1 detector upgrade | Both real detectors, dynamic head shapes, normalization/stride, refinement budgets and shutdown cleanup | 42 tests passed at upgrade; later 45 included TensorRT-plan tests and broad audit had 48 | [Upgrade](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg1_face_detection/docs/detector_upgrade_2026-10-04.md) |
| SG2 unit/process/math tests | Original crop math, projected pose/alignment, RGB/CHW normalization, score independence, expiry and ownership | 23 tests passed at build; later 25 after blur change; 50/50 controlled decisions correct: ten good accepted, ten each blurred/dark/bright/pixelated rejected | [SG2 verification](modules/sg2_face_quality/docs/verification.md) |
| SG3 unit/model/gallery tests | SQLite lifecycle, centroids, ambiguity/thresholds, profile mismatch, batching/equivalence, metadata, leases, mock blocking, independent wheel/replay and real SG4 handoff | 28 tests passed; actual two-known/four-unknown demo probes behaved correctly, but were too small/correlated to estimate real accuracy | [SG3 verification](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg3_face_recognition/docs/verification.md) |
| SG1→SG2→SG3→SG4 live-lease runs | Ordered boxes/quality, real models, two-second tensor leases, unique student ownership | Known demo 45 frames/90 known observations; street 100 frames/344 inferred unknown; classroom 257 frames/10 unknown; final tensor expiries zero after optimization | [Four-process verification](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg3_face_recognition/docs/verification.md) |
| Native SG4/core/IPC suites | Kalman/assignment, lifecycle, identity revocation/ownership, parsing, malformed messages and IPC | Initial 26 C++ + five process checks; 34 C++ at recovery audit; 36 after covariance change; Hungarian checked against exhaustive solutions in 100 trials | [Initial SG4](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg4_tracking/docs/verification.md), [audit](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/deployment_readiness.md) |
| Seeded SG4 crossings/occlusions | 32 seeds, shuffled boxes, jitter/acceleration/timestamps, gaps, unknown/weak/wrong recognition | 7,680 frames; 44,916 scored observations had zero switches/wrong or missed confirmations after warmup; 556 ambiguous observations excluded; ideal signatures, not measured biometrics | [Audit](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/deployment_readiness.md) |
| SG4 recovery/capacity/fault/load groups | Low-FPS startup, disjoint recovery, reentry, empty input, capacity eviction, 16 malformed-wire mutations, 3,000 frames/30 faces/512-value soak | All 41 groups passed after three original regressions were fixed; soak RSS ≈6.6MiB, no sustained growth beyond allowance | [Final groups](H:/CV_Project/integration/output/audit_2026-10-04/tracking_after/summary.json) |
| Real-model boundary faults | 19 expired/missing/invalid source/tensor/profile/mock/gallery cases | All passed; skipped input remained null, malformed input errored; outputs safely consumed by native SG4 | [Boundary report](H:/CV_Project/integration/output/audit_2026-10-04/boundaries/summary.json) |
| Transport pressure | Brief versus permanently stalled downstream consumer | 180 outputs recovered after brief pause; permanent stall produced explicit bounded timeout, peak SG4 RSS <17MiB | [Transport report](H:/CV_Project/integration/output/audit_2026-10-04/transport/summary.json) |
| Full four-stage audit and final-binary recheck | Six real process runs; all messages replayed through final binary; further live-lease runs | 1,946 frames/25,863 observations acquired and replayed; 345 additional final-process frames passed; unknown scenes did not inherit demo identity | [Final verification](H:/CV_Project/integration/output/audit_2026-10-04/final_verification.json) |
| SG4 dense CPU profiling | 100 warmup +200 measured frames, crowded candidate sets/512-value signatures | Final core mean: 30 faces 0.473ms, 60 faces 1.703ms, 256 faces 26.743ms; excludes models/JSON/IPC and is not Jetson FPS | [Audit](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/deployment_readiness.md) |
| SG5 policy/persistence/independence | Temporal AND thresholds, inflated upstream counts, lost/pending/weak/unlisted IDs, gaps, fragments, duplicates, restart/rollback/writer races, CSV safety and schema/import isolation | 35 tests passed; SG5 imports no model libraries; 80-frame real SG4 PUSH→SG5 PULL gave 76 eligible observations and Present | [SG5 verification](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/sg5_verification.md) |
| Independent SG5 mock | 530 frames with solid evidence, fragmented/reentered person, ghost and unseen roster member | Two expected people Present; ghost/unseen Absent; reentry merged into one row with two segments | [SG5 verification](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/sg5_verification.md) |
| First real five-stage attendance cases | Sustained 180-frame demo, brief 40-frame demo, empty 30-frame source, 60-frame unknown street | All 310 video frames passed; sustained Present with 176 qualifying observations; brief/empty/street Absent | [Five-stage report](H:/CV_Project/integration/output/sg5_validation/report.json) |
| SG5 unknown-track soak | 10,000 frames, bounded in-memory histories, no unknown persistence | 51 cached histories at end; zero persisted unknown segments; ≈361KiB traced heap growth; instrumented mean/p95 5.10/8.92ms | [SG5 verification](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/sg5_verification.md) |
| Enrollment robustness | Group photo, missing folder, empty/corrupt photos, failed import, model fingerprints | Ambiguous group rejected without changing source; bad files reported; valid reference retained; failed imports preserved active gallery | [SG5/UI verification](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/sg5_verification.md) |
| Duplicate enrollment photos | Three byte-identical copies imported with real YuNet 960/SG2/MobileFaceNet | One gallery sample, two `duplicate_photo` rejections, reference count one | [Regression test](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/app/tests/test_enrollment_duplicates.py) |
| UI/HTTP/browser checks | Import/start/stop/error/CSV, named boxes, stage totals, detector choice, diagnostic views, origin/path restrictions and responsive layout | Initial 12 app tests; later 35, currently 36. JSX setup and Windows atomic-file race fixed; final production build/browser console passed | [UI verification](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/sg5_verification.md), [app guide](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/app/README.md) |
| Simulated live capture | Newest-frame/drop handling and release through real SG1–SG5 | 30 frames passed; source was simulated, not a physical camera accuracy test | [Live fixture](H:/CV_Project/integration/output/classroom_live_validation/report.json) |
| Detector selection, all five stages | YuNet/SCRFD/960, positive demo, new gallery, brief/empty/unknown scenes | Latest eight cases/820 video frames passed. Same warmed 1080p street frames: detector medians 13.0/27.3/150.5ms for 640/960/SCRFD | [Latest fixed run](H:/CV_Project/integration/output/detector_selection/793d757b69234b79917fcb1d9bd10aa6/report.json) |
| Repeated SCface five-stage controls | Accepted/rejected pose/scale probes replayed to check temporal evidence | 720 frame invocations; expected positive probes marked, rejected probe unmarked; repeated stills are not independent video accuracy data | [Dataset audit](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/benchmarks/RESULTS.md) |
| Broad public-data regression snapshot | SG1 48 +SG2 25 +SG3 28 +SG4 IPC 5 +SG4 C++ 36 +SG5 35 +app 35 +benchmark 8 | **220** checks passed at that milestone, plus 41 tracking groups; retained as historical evidence | [Snapshot JSON](H:/CV_Project/benchmarks/output/summary.json) |
| Latest focused regression/UI snapshot | App 36 +benchmark 18; scorer/split/path/extraction checks; rendered 960 demo | **54** checks passed; UI 180 frames, named green box, one Present mark, zero console warnings/errors; these overlap earlier suites | [Face audit summary](H:/CV_Project/benchmarks/output/face_audit_summary.json) |
| TensorRT build-plan/model checks | YuNet fixed graph, SCRFD model and dynamic shapes, MobileFaceNet batch-1..8 preparation | Dry runs/model parity checks passed; **no actual TensorRT engine, Jetson inference or thermal/throughput result** | [SG1 TODO](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg1_face_detection/docs/JETSON_DEPLOYMENT_TODO.md), [SG3 TODO](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg3_face_recognition/docs/JETSON_DEPLOYMENT_TODO.md) |

## 7. Resource rights, reproducibility and remaining work

Model-weight rights and code licenses are separate. OpenCV YuNet's packaged
notice is MIT; InsightFace's supplied SCRFD/MobileFaceNet pretrained packs carry
non-commercial research restrictions. Model conversion does not change rights.
See the [upstream notice](https://github.com/deepinsight/insightface/blob/master/python-package/README.md#license)
and local [SCRFD](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg1_face_detection/sg1_face_detection/scrfd.NOTICE)
/ [MobileFaceNet](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/modules/sg3_face_recognition/sg3_recognition/mobilefacenet.NOTICE)
notices. Eventual use needs suitable rights or permitted replacement weights.

Research photo galleries/embeddings remain separate from the user's student
gallery. Source URLs, archive sizes, SHA-256, model transformations and licenses
are preserved in [earlier sources](H:/CV_Project/benchmarks/data/sources.json),
[face sources](H:/CV_Project/benchmarks/data/face_sources.json),
[Roboflow source](H:/CV_Project/benchmarks/data/roboflow_classroom_source.json)
and [dataset notices](H:/CV_Project/benchmarks/data/NOTICE.md). Reports preserve
settings, raw counts and scope. Benchmark/integration commands are in
[benchmark instructions](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/benchmarks/README.md) and
[integration instructions](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/integration/README.md).

Remaining work is recorded here rather than treated as completed:

1. Real labeled enrollment and independent known/unknown classroom captures;
   improve recognition and calibrate thresholds without tuning on test data.
2. Intended 1080p camera position/field of view, all seating regions, face size,
   exposure, motion, occlusion and camera intrinsics; validate SG2 pose/quality.
3. Labeled real face tracks for SG4 switches/fragmentation and classroom identity
   ownership. Pedestrian benchmark gains are supporting evidence only.
4. Target-built SG1/SG3 TensorRT engines and runtime adapters; rebuild SG4 for
   ARM/Linux; verify numerical decisions, full-pipeline FPS/p95, queues, 8GB
   memory, power mode and sustained thermals on Jetson Orin Nano.
5. Service supervision/restart/session rules, bounded storage and operational
   attendance review. Printed/displayed faces and recognition freshness remain
   limitations of the current pipeline.
6. Confirm model/data rights for the intended deployment and replacements.

### Recommended next collection and improvement — 4 October 2026

**Status: proposed; these resources/tests have not yet been obtained or run.**
Start with a practical pilot of 10–15 consenting volunteers, then expand to the
intended class. Collect 5–10 distinct enrollment photos per person (one person
per image, frontal/slight left/right, usual glasses and varied lighting), stored
under student-ID folders with an optional `students.csv`. Reserve separately
captured photos/videos, preferably from another session, for evaluation.

Collect three original 1080p recordings of about 3–5 minutes each: seated
front/middle/back rows; crossings/occlusion/exit/reentry; and changed lighting
with several people absent from the gallery. Keep a manual attendance list and
visible-person/entry/exit notes. Annotate face boxes and persistent person IDs
on a short crossing/occlusion excerpt for SG4. This pilot is an initial diagnostic
sample, not statistical deployment certification. The current app does not save
full source video, so record it separately and retain original files.

Record camera model, actual mode, classroom dimensions, mount position and
distance to the farthest seat. Measure native face sizes before choosing a
different lens, camera position or additional camera: 32px on both axes is only
SG2's rejection boundary, not a recognition-quality guarantee.

The next proposed SG3 experiment is an optional ResNet50 recognizer from the
[official InsightFace model packs](https://github.com/deepinsight/insightface/blob/master/python-package/docs/model_zoo.md),
alongside MobileFaceNet. Verify preprocessing, rebuild the experimental gallery,
compare on fixed development/held-out splits, and measure full-pipeline cost.
Its supplied weights retain non-commercial research restrictions; no accuracy
or Jetson performance improvement has yet been measured. Validate fresh
recognition evidence and identity ownership through SG4/SG5 in the same pilot.
Access to the intended Orin Nano 8GB, camera, power supply and cooling is needed
for eventual target-built engines and sustained runtime tests using compatible
JetPack/TensorRT versions, rather than estimating deployment FPS from Windows.

## 8. Update history and rule for future entries

### GitHub module upload — 7 October 2026

**SG1–SG5 / source publication:** the user requested upload to
[G1-A1-Automatic-attendance-sys](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys)
and selected module-only branches, with the complete integrated source on `main`.
The existing repository has two commits and an interface-instructions README;
its history is retained and that README is preserved byte-for-byte in
[the original interface document](docs/ORIGINAL_INTERFACE.md).

**Tools/configuration:** Git for Windows **2.53.0.windows.2**, PowerShell and
Python **3.11.9** prepare the upload from the existing Windows workspace. Five
branches are assigned to SG1 detection, SG2 quality, SG3 recognition, SG4 tracking
and SG5 attendance. Each retains only its module code, shared documentation and
Git housekeeping; SG4 also retains the root CMake entry point. The app,
integration and benchmark source remain on `main`. SG6 has no implementation and
no uploaded module branch. See the [branch/checkout guide](docs/GIT_BRANCHES.md).

**Access/resources:** the repository is read through Git HTTPS with the existing
credential manager. No new model, dataset or camera resource is downloaded or
executed. `.gitignore` excludes credentials, private enrollment/attendance data,
embeddings, photos/videos, generated output, downloaded models/datasets,
evaluators, development runtimes and built binaries. Public model-source JSON,
licenses/notices, Markdown reports and the historical SG4 source ZIP remain in
the source upload. Saved raw output/data evidence remains local; its historical
links and point-in-time findings are preserved. Source-document links are made
portable where the target is included.

**Verification/result:** source publication completed. The initial
234-file candidate set is 2,225,771 bytes; the credential-pattern scan found no
matches and no model/database/photo/video/embedding/executable files were
selected. The retained SG4 ZIP was inspected and contains 14 source/config/schema/
test members. A documentation-link check resolved 197 relative document targets
and all 88 absolute local evidence links, with zero missing relative links; the original README is
byte-identical. The first whitespace check reported existing blank lines at EOF
and the original README's trailing spaces. Source whitespace and the verbatim
snapshot are retained; the publication check excludes those historical formatting
conditions. The first module-branch document rewrite did not recognize an
angle-bracket Windows path containing spaces; its link parser was corrected.
Final local branch checks passed for all five branches: 43/27/30/31/14 module
files respectively, zero files from other modules, and identical non-Markdown
module source/test blobs to the integrated snapshot. After adding the audit
links, the classification is 159 included-source targets plus 128 existing local
evidence targets, with zero missing targets. The integrated source contains 235
files including the audit report. An atomic push published `main` and all five
module branches; a subsequent `git ls-remote --heads` check matched all six remote
hashes to their local commits. The initial integrated upload commit is
`5b4e79a`; the existing two-commit remote history remains its ancestor. Exact
initial verified references, file/path/equivalence checks and limitations are in the
[upload audit](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/docs/GITHUB_UPLOAD_AUDIT_2026-10-07.json). **Zero model/camera/Jetson frames or
accuracy tests were run** for this source publication task.

**Limitations:** a fresh checkout still needs dependency installation, permitted
model downloads, SG4/frontend builds and its own enrollment. Module-only branches
require the `main` checkout for cross-stage tools; they do not update `main`
automatically. Historical accuracy, retired-portrait-fixture restrictions and
pending actual Jetson/classroom validation remain unchanged.

### Live testing handoff — 6 October 2026

**SG1–SG5 app configuration:** saved Webcam input, YuNet and Observation tracker;
cleared the stale demo-video source field and set the label to `Live webcam test`.
Camera index 1, DirectShow and requested 1920×1080 are retained for user testing.
The active gallery is still the existing demo gallery; recognizing actual student
names requires importing the user's labeled photo folder. No demo was enrolled
or executed in this task.

**Tools/result:** the existing PowerShell launcher started the Python HTTP server
in the background at `http://127.0.0.1:8765` and opened the browser. One HTTP
readiness check confirmed health `ready=true`, homepage HTTP 200, and an idle
controller with the saved webcam/YuNet/Observation settings. **Zero camera/model
frames were tested**; this is server readiness, not a new live-camera or accuracy
pass. No additional dataset/download/access change occurred. The earlier camera
open failure remains unresolved pending the user's camera check/live test.
[Saved launch evidence](H:/CV_Project/integration/output/server_launch_2026_10_06/report.json).
The rejected portrait-test preference is persisted in
[AGENTS.md](AGENTS.md); historical reports are retained.

| Date | Entry | Evidence/change |
|---|---|---|
| 2026-10-04 | Initial consolidated record | Compiled SG1–SG5 implementation, tool/model provenance, R01–R12 resources, test families, fixes, unsuccessful experiments and pending deployment work from existing reports. Source/access facts for SCface and InsightFace notices rechecked. No new algorithm/performance run claimed for this documentation task. |
| 2026-10-04 | Next-step advice recorded | Added a proposed volunteer/enrollment/video/ground-truth collection plan, camera-detail measurements and an optional SG3 ResNet50 comparison. These are recommendations, not new downloads, implementation or measured results. |
| 2026-10-06 | SG4 stability alternative and app comparison | Preserved legacy/source/binary snapshot; added Observation tracker, jitter/gap recovery, current-box overlays and identity freshness guard. R13 records final suites, 805-frame recorded proxies, 32 jitter/crossing seeds each, mixed MOT outcomes, 580 real five-stage video frames, 3,000-frame soak and UI verification. Fresh external webcam could not open and remains unverified. |
| 2026-10-06 | Retired portrait demo and started user testing server | Persisted no-future-Amina/Lena-demo-test preference; saved webcam/YuNet/Observation selection, launched localhost app and verified HTTP readiness. Zero camera/model frames tested; real camera and enrollment validation remain pending. [Evidence](H:/CV_Project/integration/output/server_launch_2026_10_06/report.json). |
| 2026-10-06 | Fixed room-camera recognition gating | R14: enrollment valid but all 166 faces blocked by SG2 blur. Added optional camera-tolerant quality (30), kept Standard (80), froze session settings and exposed scores. Paired JPEG matched 0.7426; later user live run yielded 292 known observations and one Present student, without classroom accuracy ground truth. 42 selected app checks/build/desktop-mobile UI passed; fresh 20-frame diagnostic had zero detections. Two supplied files are one distinct photo. Server remains running. |
| 2026-10-07 | Publish GitHub source and five module-only branches | Uploaded 235 integrated source/documentation files on main and five isolated module trees, retaining the original history/interface README. Atomic push succeeded; all six remote hashes matched local refs. Module source/test equivalence and path checks passed; credential-pattern/excluded-artifact scans had zero matches. Corrected angle-bracket link parsing; retained historical whitespace. [Upload audit](https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/blob/main/docs/GITHUB_UPLOAD_AUDIT_2026-10-07.json); zero new model/camera/Jetson tests. |

For each future meaningful build or test, update the affected stage/resource/test
row and append an entry below this history. Preserve old results with their
scope; correct mistaken records explicitly. Use this entry format:

```text
Date / stage / purpose:
Implementation or tool/model/config change:
Resource source, version, access/license and local provenance:
Test setup, sample size, split/labels, machine and key settings:
Result, failures and concise before → after comparison:
What we changed/adopted/rejected because of it:
Evidence/report/source-file links:
Remaining limitation or next validation:
```

Do not put passwords, API keys, signed download URLs, student embeddings or
private student records into this document. Record a resource as proposed,
inspected, downloaded, executed, measured, failed, adopted or pending according
to what actually happened. Keep test counts, repeated observations and unique
people distinct; keep CPU/model-only timings separate from full-system/Jetson
timings. Claims based on a tiny or correlated sample must retain that limitation.


## Week 8 evaluation preparation 24 October 2026

SG02 purpose: create the separate requested `SG-02 (New)` evaluation copy while preserving the original folder. Inherited source commit and file hashes are in [SOURCE_PROVENANCE.json](SOURCE_PROVENANCE.json). Production quality/geometry/landmark/storage behavior and default thresholds are retained. New tools provide real YuNet demo detection, original-photo replay, 80 severe degradation controls, Standard versus blur 30 comparison, implemented basic-gates-and-resize backup, evidence viewer, camera/video viewer, three-process verifier and launchers. Retired portrait tests were replaced with supplied-photo regressions; the old fixture generator now exits with a redirect and was not executed.

Resources executed: user-supplied Database.zip, 60 photos / 20 filename person labels / three views. No external biometric dataset downloaded. Pinned MIT-licensed March 2023 OpenCV YuNet asset downloaded and SHA256 verified, 232589 bytes, hash 8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4. Python 3.12.14, NumPy 2.2.6, opencv-python 4.12.0.88, pyzmq 27.1.0, jsonschema 4.25.1; CPU only, two OpenCV threads. Exact resolved dependencies are in requirements-lock.txt. Technical references were checked in official OpenCV 4.12 and MediaPipe documentation; MediaPipe was researched only, not installed or tested.

Original-photo result: 60 detections in 60 photos; Standard accepted 16 and rejected 44. Front/Left/Right acceptance 15/1/0 out of 20 each. Overlapping reasons: pose_unreliable 34, pose_yaw 33, pose_pitch 12, pose_roll 9 and blur 7. Three Front files failed blur and two failed approximate pitch. No independent usability or physical pose ground truth exists, so this is not accuracy. Severe transformations of the same 20 Front sources produced all 80 expected reason hits, 20 each blur/dark/bright/small. They are controlled correlated probes using propagated actual source boxes, not independent subjects or classroom footage.

Fixed parameter comparison: blur 30 accepted 19, Standard 16; basic gates and resize passed 53 but omits pose and alignment. Standard remains the selected provisional baseline. No threshold was fitted to claim higher accuracy. Full SG02 frame mean/median/p95 81.9/76.8/115.1 ms including input load/validation and artifact writing, excluding detector, recognition and GUI. Sequential single-run per-face means 54.26/45.78/2.54 ms for Standard/blur30/backup have no repeated-trial uncertainty. No target Jetson FPS or GPU run.

Correctness evidence: all 25 tests passed with no skips, failures or errors. These cover original geometry/storage/schema/mock IPC plus real supplied-photo regressions. Separate processes replayed all 60 archived source messages through real SG02 and a validating downstream fixture; 16 accepted tensors, source affine warps and unique artifact paths verified. Upstream helper is not the team's SG01 implementation and downstream helper is not SG03 recognition. Archived PUSH/PULL success is not sustained live delivery. Counts overlap and are not pooled. The Windows DirectShow camera probe captured three 640 by 480 frames at index 0. No camera recording or identity experiment was made.

Failures and fixes: inherited GitHub main source could not be read (Repository not found); retained on-disk source and documented shared-repository access blocker. Initial hidden HTTP viewer returned an empty response because pythonw has no stderr; override default request logging and recheck actual browser/HTTP output. Existing historical H drive reports were not silently converted to current evidence. Pose-related front-photo rejections remain an explicit calibration concern rather than a threshold change.

Evidence: [current result summary](evaluation/results/latest.json), run `run-20261024-132450` with CSV, manifest, JSONL, source/normalized files and previews; [unit summary](evaluation/results/unit_tests.json), [unit log](evaluation/results/unit_tests.log), [IPC report](evaluation/results/ipc_latest.json), [camera probe](evaluation/results/camera_probe_0.log), [current results narrative](documentation/CURRENT_RESULTS.md). The generated [72-question guide](documentation/SG02_Week8_Evaluation_Guide.pdf) and [data/readiness plan](documentation/SG02_Data_and_Readiness_Plan.pdf) cover rubric, code, comparative rationale, missing video/labels, real team coordination and target evidence.

Remaining work: independently recorded classroom video and usability labels, real camera calibration/pose validation, held-out evaluation and real SG01/SG03 integration; actual SG06 Jetson boot/environment/camera evidence; reviewed shared repository and real board/meeting/ownership records. No new SG03 recognition, SG04 tracking or SG05 attendance result is claimed. The local Git snapshot records automated preparation only and no remote publication.

## SG02 algorithm explanation and read only repository review 24 October 2026

Purpose and scope: document each SG02 algorithm's function, selection reason, configuration, code location and limit; narrow evaluation support to SG01 input, SG03 tensor/recognition impact and shared SG06 platform evidence. The user explicitly prohibited GitHub changes. Authenticated browser read access to the private repository and live board succeeded after the earlier Git CLI Repository not found response. No remote branch, code, issue, task, comment, assignment, status or setting was changed.

Resources inspected: main source commit 42da6149e46c3b6df822bf87c5d6d0ebc4431376, obtained using GitHub Download ZIP. The ZIP comment identifies the commit; reference/snapshot_provenance.json records its SHA256 and source inventory. The 287 archive members total 2234483 uncompressed bytes. Extraction validated names, target containment and link/size limits. Read-only board/issue/history text is retained in reference, which is excluded from local Git staging. These are downloaded/inspected sources, not newly executed neighboring models. No GitHub connector connection or CLI clone access is claimed.

Static result: every SG02 production file matches the reviewed main copy. SG01 output versus SG02 input and SG02 output versus SG03 input schemas are equal as JSON. SG03 source normalization matches RGB CHW float32 112 by 112 with mean/std 127.5. Evidence: reference/sg02_interface_static_check.json. Actual SG01/SG03 execution in this local package remains a separate integration step; the existing local IPC evidence uses the explicitly documented helper fixtures.

Your board task: W5 | SG2 | Evaluate preprocessing/alignment alternatives is Todo and has no assignee. It requests before/after examples, accept/reject statistics, quantitative quality, downstream recognition impact, versioned thresholds/README and mock ROI output for SG03. Local experiments cover the examples/statistics/alternatives/tensor output; real paired SG03 impact remains pending. The supplied Week 5 rubric makes reference ranking an optional bonus, while shared issue 2 remains an open team task; no candidate score, hardware result or meeting record is invented. A commit titled test commit form jetson changes only blank README lines, so its title was not treated as target validation. Contribution history is not mapped to individual subgroup ownership without evidence.

Artifacts: documentation/SG02_Algorithms_Explained.pdf and Markdown; updated SG02-focused evaluation guide, data/readiness plan, README, GITHUB_AND_TEAM_HANDOFF.md and launchers. PDF pages are rendered and inspected; document links and static invariants are checked. No expensive model/hardware tests were rerun for this documentation-only update. Earlier 60-photo, 80-control, 25-test and 60-frame process counts remain unchanged and are not pooled with source inspection.

Remaining limits: provisional quality/pose thresholds, independent classroom labels/video, true downstream recognition-impact experiment, actual SG02 ownership/coordination evidence and physical Jetson readiness. Only local files were finalized.

## SG02-only publication 24 October 2026

The user subsequently authorized publishing only SG02 after signing in as abdulrehman543778. The existing `sg2-face-quality` branch was inspected and downloaded at dd7ad9c90c8d7064069ed4c075588159cc4bab80 before preparing the update. The branch already contains SG02 production source; this update adds the Week 8 evaluation scripts, documentation, configuration alternative, supplied-photo regressions and launchers. Production quality/geometry/landmark/storage code remains unchanged.

Scope: this subgroup branch only. Main and other subgroup branches, board assignments/statuses, issues and repository settings are outside this publication. Raw student photos, videos, generated crops/tensors/reports, models, credentials, runtime and read-only team snapshots are excluded; they remain local. Shared root files describe SG02 setup and preserve the existing historical project record. No SG06 implementation or course-rubric copies are uploaded.

Access: browser authentication works; noninteractive Git CLI still returned Repository not found, so source was committed through the authenticated GitHub upload interface. This is not a command-line push or a new model/hardware execution. Existing 25-test, 60-photo, 80-control and 60-frame evidence retains its original date and limitations. Fresh checkouts require SETUP.cmd and private data provisioning before reproducing those results.

Publication verified at commit f18f4f0a95153fefe81265eecd7a8d555421c4db: an independently downloaded exact-commit ZIP contains 69 source/document files. All 42 changed paths match the prepared publication manifest byte-for-byte by SHA256, with no unexpected differences from the downloaded SG02 baseline. The SG02 production package is unchanged, and the preexisting historical record is preserved. No other subgroup implementation, photos, face artifacts, model weights or runtime is present. Duplicate branch ZIP download attempts did not complete; downloading the uniquely named exact-commit archive resolved the verification step. This subsequent record update documents that completed verification.

The user then asked whether results were included. The README/PDFs already contain numerical results; additional publication exports are documentation/SG02_Results_Summary.json and SG02_Results_Comparison.csv. They are generated from the existing saved reports using a whitelist of aggregate fields and include source-report SHA256 values for traceability. Checks confirm the reported 16/60 Standard decisions, 25 tests and 16 verified tensors, and exclude all source person labels, per-person records, face geometry and artifact data. This is a report export/privacy check, not a new accuracy or hardware measurement. These aggregate files and their README/current-results links are published only to the same SG02 branch.

## Real classroom-video evaluation 24 October 2026

Three existing 2560 by 1440, 25 fps videos were located beside the SG02 folder. The earlier request for classroom footage missed these files. The full recording reports 4197.4 seconds; the 60-minute and busy 900.16-second extracts appear to share that session, so they are not independent recordings. The busy clip is used for a fixed 180-frame sampled run with the existing YuNet adapter at maximum side 960 and threshold 0.7, real Standard SG02, preexisting blur30 alternative and basic-gates/resize backup. No quality threshold is fitted or production algorithm changed.

Completed run video-20261024-174801: 6449 repeated face observations in 180 decoded samples; Standard accepts 1364 and rejects 5085. All 1364 accepted Standard tensors and every accepted blur30 tensor pass shape/dtype/range/contiguity, RGB normalization and original-frame affine-warp checks. Every requested seek is verified, and decoded input pixels remain unchanged. These are direct QualityProcessor checks; V1 artifact/transport testing remains the separate existing 60-frame IPC evidence. Counts represent repeated observations, not unique people or accuracy.

Failure/fix: the initial run stopped at advertised frame 22503. Separate probes show 22500 through 22503 unreadable and 22499 readable. The runner now verifies the endpoint before freezing its sample schedule, records four unreadable trailing index entries and fails on any unreadable interior sample. The successful run spans 0 through 22499 with all 180 samples decoded; it does not silently skip failures. The incomplete attempt and private diagnostics are retained. No source video is edited.

Resources/evidence: source SHA256 2de2ead8c4a3214816f60b6becfb94810bff9c0231dbbb0518d91fa7a1786b45; source metadata, model hash and configs in documentation/SG02_Video_Results.json. Private selected-frame crops, diagnostics, tensors and a blank manual-label sheet stay under evaluation/results/video-20261024-174801. No person IDs are inferred. Twelve displayed moments were selected uniformly before observing their outcomes. The separate six-frame 960/1920 adapter pilot is exploratory; more detections/acceptances do not establish higher accuracy. Timings are one Windows CPU run with two OpenCV threads, exclude decoding/detection/storage/checks from quality-call sums and have no repeated-trial uncertainty. No full-frame continuous, SG03 recognition, attendance, liveness, Jetson or GPU result is claimed.

Artifacts: evaluation/video_evaluation.py and video.html, RUN_VIDEO_EVALUATION.cmd, OPEN_VIDEO_RESULTS.cmd, video aggregate JSON/CSV and classroom report; existing guides/data needs are updated. Missing work is manual usability/detection/pose labels, independent-session validation, camera calibration, paired SG03 impact and physical SG06 target evidence. Source and aggregate publication remain scoped to SG02; raw video and face data stay local.

Verification after adding video tooling: the same 25 existing unit/regression checks pass again with zero failures/errors/skips; this is not 25 additional independent tests. Log/report: evaluation/results/video-20261024-174801/unit_after_video.log and unit_after_video.json. Two invalid CLI cases return the intended usage error. The viewer's final-frame navigation, accepted/rejected filters and actual ROI/aligned images were checked in the browser. JavaScript syntax, all 72 guide questions, matching output/project PDF copies and all 29 rendered PDF pages were reviewed. No further model benchmark was run during document/layout checks.


## SG02 camera recovery and alignment extension - 24 October 2026

User request: address all classroom rejection reasons, distinguish undetected faces from SG02 quality rejections, and attempt alignment for the fixed camera view. This supersedes the earlier unchanged-production snapshot for this opt-in extension. The Standard quality/geometry/landmark implementation and default behavior are retained; CLI selection and a new recovery module are added. No other subgroup implementation is edited.

Implemented resources: RecoveryProcessor and RetryLandmarks in recovery.py; the same pinned MIT March 2023 YuNet asset/hash, OpenCV 4.12.0.88 and NumPy 2.2.6 on Windows CPU, with two OpenCV threads. No additional model was downloaded for this recovery experiment. SVD similarity alignment happens before final pose gating. Central original-pixel coverage must be at least 98%, alignment RMS at most 12 pixels, and the original clipping/blur/32-pixel size safeguards remain. Bounded gamma 0.6 to 1.6 may clear moderate exposure failure only with original mean 25 to 230, gray standard deviation at least 8 and no excessive clipping. Landmark retries use native/enlarged context, luminance CLAHE and +/-30-degree inference rotations, inverse-mapped with box IoU at least 0.3.

The approximate yaw/pitch/roll policy is explicitly expanded from 45/35/30 to 60/50/85 degrees. This is provisional tolerance, not camera calibration or proven recognition improvement. Roll scoring reflects the corrected orientation. Severe/unreliable poses may have diagnostic aligned previews but no emitted tensor. No generative restoration, self-occluded texture synthesis, identity inference or tracking is used in the recovery processor.

Paired run recovery-20261024-183529 uses the same 180 verified samples and 6,449 original boxes as baseline video-20261024-174801. Video SHA256: 2de2ead8c4a3214816f60b6becfb94810bff9c0231dbbb0518d91fa7a1786b45. Baseline decisions were read from its complete diagnostics, with 3,042 actual SG02 landmark sets reused where valid. Recovery accepts 2,340 and rejects 4,109: 977 reject-to-accept, 1,363 accept-to-accept, 4,108 reject-to-reject and one accept-to-reject. All 2,340 accepted RGB/tensors were verified against original-frame warp plus recorded gamma, normalization, shape/dtype/range/contiguity. Sixteen accepted outputs use gamma; 3,331 alignment previews include rejected diagnostics. Original source hashes, seeks and unchanged pixels were checked. These are exploratory decisions on the development session, not accuracy, unique people or held-out validation. Timing uses landmark reuse and is not comparable to full baseline inference or end-to-end FPS.

Separate detection pilot: 12 uniform moments; full960 plus four overlapping tiles covering 60% of each image axis at maximum side 1536; YuNet score 0.7; global NMS 0.35 and one-to-one greedy IoU matching at 0.35. There were 427 baseline boxes, 477 hypotheses, 427 matches, 50 additional candidates, no unmatched baseline boxes and 17 additional candidates passing recovery. Mean detector wall time was 2,231.1 ms per sampled frame on Windows CPU. This is a slower upstream helper, not the team's SG01, measured recall or deployment FPS. Pilot counts are not pooled with the paired quality observations.

Failures/fixes: the first 10 new tests had three failures. Two exposure fixtures had gray contrast below the conservative standard-deviation guard of 8. They were replaced with textured controlled inputs, retaining the guard. A severe-yaw preview exposed an overly narrow mouth/eye geometry ratio: the plausibility ceiling was widened from 2.2 to 4 to permit diagnostic previews, while the 60-degree yaw gate still rejects the severe pose. The subsequent 10 checks and complete 35-check recovery milestone suite passed, including the earlier 25. Synthetic controls isolate geometry/boundaries; the 180-frame experiment uses real footage. Counts are not pooled as independent data.

Real CLI check: one classroom frame with 33 supplied boxes passed the file-backed V1 path using --camera-recovery. All 16 accepted saved RGB/tensors were independently verified against the source warp, gamma and normalization; rejected faces had no tensor. The profile correctly records classroom-recovery-v1 and yaw 60. Evidence: evaluation/results/recovery-20261024-183529/cli_check_summary.json. This is not SG03 recognition or additional independent video data.

Primary references inspected: OpenCV 4.12 YuNet/alignment tutorial https://docs.opencv.org/4.12.0/d0/dd4/tutorial_dnn_face.html ; pose/intrinsics https://docs.opencv.org/4.12.0/d5/d1f/calib3d_solvePnP.html ; CLAHE https://docs.opencv.org/4.12.0/d5/daf/tutorial_py_histogram_equalization.html . No alternative learned model was executed for this recovery milestone.

Artifacts: recovery.py, classroom_recovery.json, opt-in CLI/live-demo flags, classroom_detector.py, camera_recovery_evaluation.py, recovery.html, test_recovery.py, launchers, a PDF/Markdown supplement, aggregate JSON/CSV and README/current-results/algorithm/data-plan addenda. Five final PDF pages were visually inspected after correcting a reference orphan; previous guides retain their historical baseline scope. Browser checks cover filters, final-frame navigation and actual crop/alignment images. Individual diagnostics, videos, face crops and tensors remain ignored local data. Calibrated pose, held-out labels, real downstream recognition impact and physical Jetson evidence were still pending at this milestone.

## Matching objective and human label workflow - 24 October 2026

The user clarified that the target is correct matching after SG02 preprocessing, with at least 30 of approximately 40 visible people named, and offered to identify classroom crops. The user confirmed there are no enrollment photos beyond the database. The supplied gallery has 20 distinct filename identities with three images each; it cannot name 30 different people without additional enrollment. Do not equate quality acceptance, classifier name coverage or manual labels with correct automatic matches.

A local blind review task was prepared before viewing identity predictions: development frame 754 has 40 detection observations; evaluation frame 17596 has 42. These moments were selected by time and box count, not recognition success. Development named crops may expand enrollment; evaluation labels only score results and never enroll. This is a separated same-recording development/evaluation exercise, not independent-session validation. Unknown-to-human and unclear labels do not prove someone is out of the gallery. Names are supplied only by the user, not inferred by the assistant.

The local service binds only to 127.0.0.1:8870, validates origin/host and known observation IDs, saves atomically with a revision log, and prevents evaluation labels from becoming enrollment. Four dedicated label-validation/persistence tests pass. The user reported some wrong initial names; the UI was returned to observation 8, and corrections preserve prior revisions. Existing labels were not erased or changed by the assistant.

The local downstream comparison evaluates seven preprocessing settings with two model families and two gallery score rules (28 predefined settings). The models and their actual execution/measurements are recorded in the subsequent comparison entry. Person-level labels, gallery embeddings and predictions stay in ignored evaluation/results; publication is limited to SG02 source/docs and anonymous aggregates. The naming target remains unverified until sufficient corrected human labels and independent tests exist.

## Final matching execution and revised objective - 24 October 2026

The user completed all names they can provide, requested comparison against the original database and Unnamed display aliases, declined further evaluation labels, and then explicitly retired the fixed 30-of-40 target. That supersedes the earlier objective entry. The practical objective is correct enrolled assignments, few wrong assignments and explicit Unknown, with coverage reported on the labels actually available. No quota-driven threshold deployment is made.

Final executed runs: original-gallery matching-20261024-193819 and expanded-gallery matching-20261024-193917, matching-comparison-v2. Original video SHA256 is verified before probes, raw label bytes are snapshotted/hash-checked, exact existing roster normalization is used only for comparison. Human labels: 31 named development observations (15 original-gallery names, 16 new names), nine Unknown observations displayed Unnamed 1-9. Expanded enrollment has 36 identities; all 42 later-frame identities remain unlabeled. Unnamed aliases are observations, not persistent identities. The user cannot identify more; no fabricated identity truth or accuracy is added.

Actual CPU models: MobileFaceNet W600K (prepared SHA256 99f07803db1a1467b78a544edd7e4667d0a842cfa36a87a2f8dac8e7cc256363), OpenCV SFace (0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79), and ResNet50 W600K (4c06341c33c2ca1f86781dab0e829f88ad5b64be9fba56e56bc9ebdefc619e43). Official InsightFace v0.7 buffalo_sc / buffalo_l and OpenCV Zoo sources were checked; InsightFace weights retain noncommercial research terms, SFace Apache 2.0. Runtime ONNX Runtime 1.30.0 / ONNX 1.19.0 were added to the optional pinned recognition environment. SG03 weights/family/preprocessing were inspected but its implementation is not copied or published. Mobile/ResNet use normalized RGB CHW; SFace receives BGR pixels and its own internal preprocessing. MobileFaceNet/ResNet50 embeddings are 512-dimensional; the executed SFace vectors are 128-dimensional, verified from the private caches. Model families are never mixed.

Seven lighter-model variants (box_resize, similarity, gated recovery, CLAHE, gamma, mild_unsharp, flip_ensemble) and centroid/multi_view_max scores give 28 settings; two ResNet50 variants with both scoring rules add four. ResNet50 full seven-variant attempt was stopped for excessive CPU time; its incomplete run has failure.json and cache is retained. Later bounded two-variant runs completed. v2 permits a validated diagnostic landmark retry for original crops at least 24 pixels even when quality gating rejects; this does not emit an accepted tensor for a rejected face. Content/model-hash caches share identical original inputs and keep flip ensembles distinct.

Final original-photo leave-one-image-out best counts: Mobile 29/60, SFace 51/60, ResNet50 56/60 correct; zero wrong at those selected settings, three unaligned. This holds out images, not people. Fixed starting-threshold original-gallery classroom best correct names: 0/15, 6/15, 5/15 respectively, with zero wrong among the 31 named labels in those settings. Development calibration explores 1,536 settings/threshold/margin combinations and selects ResNet50 similarity centroid, threshold 0.20/margin 0.00: 11 correct names of 15 enrolled, four enrolled Unknown, 16 correct unenrolled rejections, zero observed wrong among 31 named labels. One additional emitted name belongs to an unscorable Unnamed observation; it is not counted correct. Selection and scoring use the same small development set, so no held-out error-rate claim. Defaults are unchanged; the proposal remains review-only.

Expanded later frame: max 18 named predictions at default points; 28 calibrated candidates, correctness unavailable because zero manual identity labels. Neither is verified attendance or a target. Initial matching reporting included Unknown-to-human crops as scorable strangers; that error was corrected, the previous summary retained as summary_before_name_audit.json and duplicate names resolved per frame before scoring. The nine human-Unknown observations are now excluded from identity scoring. No biometric data/individual names are included in publication.

Verification: complete 46-test suite passes with zero failures/errors/skips (includes earlier milestones, not additive). Dedicated checks cover label persistence/evaluation separation, correct-name versus correct-Unknown counting, duplicate identity handling, cache correctness and diagnostic retry. Existing real 180-frame recovery comparison and file-backed V1 tensor verification remain valid; no expensive benchmark was repeated just for the objective change. Anonymous exports, localhost viewers, report and source were checked. Remaining evidence: independent-session labeled identities/quality, calibrated camera geometry, selected recognition policy tested with real SG03 services, and physical Jetson timing/SG06 integration.

Update history: 24 October 2026 - completed three-model dataset check, preserved reporting/CPU-attempt limitations, saved human Unknown aliases, retired the fixed naming quota, and prepared the final SG02-only source/anonymous evidence handoff.

Final artifact QA: the seven-page recovery/matching supplement was rendered to PNG and every page inspected; a long table header on page 7 was shortened and rechecked. The localhost matching viewer was checked for all 32 settings, dataset totals, Unknown aliases and explicit unmeasured later-frame correctness. No camera was opened. The original four PDFs remain unchanged point-in-time guides.

# SG02 Week 8 Evaluation Guide

CS477 Computer Vision Attendance Monitoring

Prepared 24 October 2026 for the evaluation expected on 28 October 2026

SG02 is a working PC prototype for face quality assessment, alignment and preprocessing. It consumes original face pixels and detector boxes, rejects unsuitable observations, and emits aligned RGB faces and normalized tensors for SG03. This package includes reproducible photo and sampled classroom-video demos, a live webcam viewer, comparative experiments, V1 contracts and measured correctness checks. Physical Jetson readiness and shared GitHub governance still require team evidence.

## 1 What is ready to demonstrate

The inherited SG02 production algorithm is retained. New work adds the supplied-photo experiment, 80 severe degradation probes, a blur-threshold comparison, an implemented basic fallback, a local evidence viewer, a real detector adapter, a three-process verifier, regression tests using the supplied photos, launchers and evaluation documentation. SOURCE_PROVENANCE.json identifies the inherited source. Historical PROJECT_RECORD.md measurements describe earlier work and are not new results from this laptop run.

| Evidence | Result from this preparation |
| Original inputs | 60 photos with 20 filename person labels and 3 views each |
| Real detector observations | One face found in each photo by the demo YuNet adapter |
| Standard SG02 | 16 accepted and 44 rejected face observations |
| Per view | Front 15 of 20 accepted; Left 1 of 20; Right 0 of 20 |
| Controlled degradations | Expected reason found in all 20 blur, 20 dark, 20 bright and 20 small probes |
| Correctness suite | 25 tests passed with no failures, errors or skips |
| Three process handoff | 60 frames and 60 faces; all 16 accepted tensors verified |
| Windows camera probe | Camera index 0 returned 3 frames at 640 by 480 |
| Sampled classroom video | 180 frames; 6449 repeated face observations; 1364 accepted; all accepted tensors verified |

These are operational and diagnostic results. The original photos have person/view filename labels but no independent usability or pose-angle ground truth. The controlled transformations share their source photos. No classroom recognition accuracy, attendance accuracy, physical liveness result or Jetson performance is established.

## 2 Map the evidence to the marking scheme

Your own technical demonstration is SG02: image usability, alignment and normalized output. From SG01 obtain an original BGR frame plus original-coordinate boxes and file lifetime. From SG03 obtain confirmation/consumption of the RGB CHW float32 112 by 112 tensor; measure recognition impact jointly if claiming it. SG06 supplies shared Jetson boot/environment/camera evidence. SG04/SG05 internals are outside your SG02 demonstration.

Authenticated browser review confirmed the existing repository and board at main commit 42da6149e46c3b6df822bf87c5d6d0ebc4431376. Your SG02 task was Todo with no assignee; local examples, statistics and alternatives are prepared, while real SG03 impact and actual ownership remain follow-up. SG01/SG02 and SG02/SG03 schema snapshots match. Source/static checks are distinct from live neighbor execution. SG02 source, guides and aggregate results were subsequently published to sg2-face-quality under user authorization. Main and the other subgroup branches remain unchanged; board ownership still needs team action.

| Week 8 criterion | Marks | What to show |
| Working prototype | 7 | OPEN_EVALUATION.cmd and OPEN_VIDEO_RESULTS.cmd; inspect accepted/rejected faces; optionally LIVE_CAMERA.cmd |
| Primary and backup selection | 4 | Results and comparison tab; explain measured tradeoffs and researched MediaPipe alternative |
| V1 contract and reproducibility | 2 | Schema files, example messages, RUN_EVALUATION.cmd and normalization checks |
| Preliminary results and limits | 2 | Saved measurements, controlled failures, pose limitations and data plan |
| Shared repository structure and commits | 3 | Local source snapshot plus the team's actual reviewed GitHub contributions |
| Project board with real owners and blockers | 3 | Team's live board; local handoff document is a template |
| README dependencies and evidence | 2 | Root README and module guide with current commands |
| Coordination record | 2 | Actual meeting notes and SG01/SG03 interface decisions |
| Jetson boots and environment identified | 2 | SG06 dated target evidence |
| Core development stack | 1 | Target Python Git OpenCV and any required CUDA/PyTorch evidence |
| Camera acquisition and blockers | 2 | Actual target capture; laptop probe is separate evidence |

The Week 8 PDF allows development-PC prototypes and standardized upstream inputs. The semester guide also expects progressive integration. This package uses a real detector adapter and real SG02 with a downstream validator; replacing helpers with the team's actual SG01 and SG03 remains a team integration action. Neither unverified hardware nor templates should be presented as completed shared evidence.

## 3 Seven minute demonstration

1. Explain the module in 30 seconds: camera to SG01 boxes, SG02 quality/alignment, SG03 identity, SG04 tracking and SG05 attendance. Point out that SG02 never assigns a student identity.
2. Open Photo review. Select an accepted front photo. Show the original box, exact ROI, five landmarks, quality measurements and aligned 112 by 112 RGB output. Expand the output descriptor to show shape, color order and normalization.
3. Select a rejected side view and a rejected front view. Explain the actual reasons. A rejected observation has no normalized artifact. Show that detection confidence and quality are different values.
4. Open Controlled failures. Show blur, dark, bright and small examples. Explain that the same real box is propagated to isolate SG02 from detector misses; quality processing remains real.
5. Open Results and comparison. State 16 of 60 accepted under Standard, 19 under blur 30, and 53 passing the basic fallback. Explain why higher acceptance alone is not better accuracy. Then open OPEN_VIDEO_RESULTS.cmd and show one fixed classroom moment with its accepted/rejected crops; quote the separate video report.
6. Run RUN_TESTS.cmd or show its saved log. Run RUN_IPC_DEMO.cmd to demonstrate separate-process handoff and tensor verification. Keep the saved reports available if a live command is interrupted.
7. Open the actual team board and SG06 target evidence. Close by stating the remaining classroom labels, calibration and Jetson work. If time permits, run LIVE_CAMERA.cmd and press Q or Escape to exit.

RUN_VIDEO_EVALUATION.cmd processes a 180-frame sample across the busy classroom clip and takes several minutes; demonstrate its saved viewer during evaluation. The first RUN_EVALUATION.cmd execution reprocesses all images and controls and can take a few minutes. Prepare the saved viewer before the evaluator arrives. The model and environment are already installed locally; no internet is needed for the prepared demo. SETUP.cmd needs internet when rebuilding a missing environment or model.

## 4 Selected method and backup

The companion documentation/SG02_Algorithms_Explained.pdf explains each algorithm, its purpose, operation, selection reason, source file and limitation in detail.

Primary processing uses original-pixel crop extraction, size and exposure gates, Laplacian variance for blur, YuNet five-point landmarks, SQPnP with generic head geometry, a weighted quality score, similarity alignment and explicit RGB normalization. Cheap gates run before landmark inference. This avoids expensive geometry for clearly invalid crops and retains interpretable rejection reasons.

The implemented backup applies size, blur and exposure gates, then resizes the crop to 112 by 112 RGB. It can keep a basic pipeline available if landmark/pose processing is unavailable, but it cannot replace geometric alignment or pose rejection. It is benchmarked as a comparison only; the production SG02 path does not silently fall back to unaligned outputs.

MediaPipe Face Landmarker is a researched alternative with denser face geometry. Its official task supports face landmarks and transformation outputs. It may be useful for a future pose comparison, but its target compatibility, accuracy and runtime have not been measured here. It is not an implemented or benchmarked component of this package.

| Same original observations | Accepted | Rejected | Mean CPU time per face |
| Standard blur 80 | 16 | 44 | 54.26 ms |
| Camera tolerant blur 30 | 19 | 41 | 45.78 ms |
| Basic gates and resize | 53 | 7 | 2.54 ms |

These are single-run, sequential measurements under the current laptop workload. The primary comparison timings cover process_face, while the saved full SG02 timings additionally include frame loading, validation and artifact writing. There are no repeated randomized benchmark trials or uncertainty estimates, so small timing differences should not be treated as stable speed rankings.

## 5 Configuration and measured failures

| Gate or operation | Current default |
| Original face dimensions | Width and height at least 32 pixels |
| Blur | Laplacian variance at least 80; target score variance 300 |
| Blur measurement scale | Downsample only ROIs larger than 256 pixels on the longest side |
| Exposure | Mean gray 45 to 210; dark fraction at most 0.65; bright fraction at most 0.50 |
| Extreme exposure pixels | Dark gray at most 10; bright gray at least 245 |
| Pose bounds | Absolute yaw at most 45, pitch 35 and roll 30 degrees |
| Pose reliability | Reprojection RMS divided by eye distance at most 0.12 |
| Combined quality | At least 0.45 after hard gates |
| Output | RGB HWC uint8 112 by 112 and RGB CHW float32 3 by 112 by 112 |
| Tensor normalization | Each channel uses mean 127.5 and standard deviation 127.5 |

Among original observations, reason counts were pose_unreliable 34, pose_yaw 33, pose_pitch 12, pose_roll 9 and blur 7. Reasons overlap. Three front photos failed blur and two front photos failed the approximate pitch gate. A Front filename is not calibrated zero pitch. These cases motivate camera calibration, physical pose labels and a denser-geometry comparison; they do not justify removing the gate without validation.

Quality is the weighted geometric mean: blur^0.35 times illumination^0.25 times pose^0.25 times size^0.15. Components lie in [0,1]. Blur is min(1, sqrt(variance/300)); illumination is max(0, 1-abs(mean-127.5)/127.5); size saturates at twice the minimum dimensions; pose uses nonnegative cosines of yaw, pitch and roll. Missing pose gives zero combined score. Detector confidence is not included.

The mean complete SG02 processing time was 81.9 ms per photo, median 76.8 ms and p95 115.1 ms on Windows CPU with two OpenCV threads. It includes input validation/load, processing and artifact writing, and excludes the upstream detector, downstream recognition and GUI. It is not end-to-end video latency or target Jetson FPS.

## 6 Code walkthrough and contracts

The first seven files below are in modules/sg2_face_quality/sg2_face_quality. The remaining paths are relative to the project root.

| File within the project | What to explain |
| quality.py | Early gates, score components, acceptance and rejection |
| geometry.py | Original crop bounds, pose, similarity transform and normalization |
| landmarks.py | Contextual ROI and landmark association with source box |
| config.py | Validated configurable thresholds |
| pipeline.py | V1 envelope, unavailable source handling and artifact descriptors |
| storage.py | Path bounds, dtype/shape checks, quotas, atomic files and leases |
| cli.py | Offline processing, live transport, mocks and profiling |
| evaluation/adapter.py | Real YuNet demo detection and SG01-compatible message construction |
| evaluation/run_evaluation.py | Exact inputs, controls, comparison, CSV and report generation |
| evaluation/ipc_demo.py | Three processes and independently checked tensor/warp handoff |
| evaluation/test_student_data.py | Real-model regressions using supplied student photos |

Input boxes are [x,y,width,height] in original-frame pixels with a top-left origin. The original frame is immutable uint8 BGR HWC in an absolute .npy path with dimensions and an expiry descriptor. Cropping uses floor for starting coordinates and ceil for the far edge; fractional detection dimensions remain the size evidence.

The output preserves stream/frame/timestamp, source box, detector confidence, quality, accepted flag, reason list, diagnostic metrics, available pose/landmarks and artifact descriptors. Accepted faces produce 112 by 112 RGB plus CHW float32 normalized by (pixel-127.5)/127.5. Rejected faces have null aligned image and tensor. Missing or expired source files are input failures, not image-quality failures. Empty detections still produce a valid empty face list.

The production schema version is 1. Live PUB/SUB commonly uses 5501 to SG02 and 5502 onward. Deterministic tests use PUSH/PULL. Default live tensor leases are two seconds; the saved-input demonstration explicitly archives bounded artifacts. The same filesystem namespace must be visible to producer and consumer. A TCP endpoint does not make a Windows path readable on another machine.

## 7 Questions about module scope

### Q1 What problem does SG02 solve

It separates image-usability failures from identity-recognition failures and provides consistent inputs for SG03. A confidently detected face can still be blurred, tiny, poorly exposed or badly posed.

### Q2 Where does SG02 sit in the full system

It follows SG01 detection and precedes SG03 recognition. SG04 maintains tracks and temporal identity evidence; SG05 decides attendance; SG06 integrates and deploys the system.

### Q3 Does SG02 recognize students or mark attendance

No. It outputs usability decisions and normalized faces. The filename person labels organize this experiment and are never used by the quality algorithm.

### Q4 Why not pass every detected face to recognition

Low-detail or distorted inputs can waste computation and produce unreliable identity matches. Filtering may reduce those risks, but excessive filtering reduces coverage, so both false acceptance and false rejection need measurement.

### Q5 Did we train YuNet or a quality network

No. YuNet is a pretrained landmark/detection asset. Quality gates and the combined score are explicit mathematical rules; no quality classifier was trained on these 60 photos.

### Q6 What code was already present

The SG02 package, geometry, quality, schema, storage, CLI and baseline tests were supplied. This preparation added reproducible current-data evidence and demonstration tooling. Use SOURCE_PROVENANCE.json and the local change history to distinguish them.

### Q7 What is a prototype versus a deployed system

This is an executable Windows CPU prototype with saved-input and webcam paths. Deployment requires the actual Jetson environment, camera, sustained profiling and real neighboring modules. A prototype can meet the Week 8 software demonstration requirement without proving final deployment.

### Q8 Is a high quality score a probability of correct recognition

No. It is a bounded heuristic built from configured components. It is independent of detector confidence and is not calibrated against identity correctness.

## 8 Questions about quality measurement

### Q9 How is blur measured

Convert the exact source ROI to gray, optionally downsample a large ROI to a longest side of 256 pixels, compute the Laplacian and take its variance. Low variance indicates weak high-frequency structure under this heuristic.

### Q10 Why use Laplacian variance

It is inexpensive, easy to interpret and available in OpenCV. Its weaknesses include sensitivity to texture, image noise, scale and sharpening, so threshold validation is necessary.

### Q11 Why is the blur threshold 80

It is the inherited provisional operating cutoff. It is not a universal constant or a value statistically calibrated on this classroom. The fixed comparison tests 30 as an alternative without declaring it more accurate.

### Q12 Why normalize only the blur measurement scale

Resolution changes Laplacian variance. Bounding large ROIs makes that measurement more comparable. Original size and exposure evidence are retained, and small faces are never upscaled to manufacture detail.

### Q13 Why check original dimensions before resizing

Resizing a 20-pixel face to 112 pixels does not recover the missing facial information. The gate uses original fractional detection dimensions, not the resized image dimensions.

### Q14 How is illumination tested

Use grayscale mean plus fractions of pixels at or below 10 and at or above 245. Mean and saturation checks complement each other; an average can hide clipped dark or bright regions.

### Q15 Why not apply histogram equalization to every face

It can change texture and noise and may conflict with the recognizer's expected distribution. This baseline reports exposure problems and preserves original evidence; enhancement requires a controlled downstream recognition experiment.

### Q16 What are hard gates and the combined score

Hard gates enforce minimum size, blur, exposure, pose reliability and angle limits. The score ranks the remaining image evidence. A high score does not override a hard rejection.

### Q17 Why use a geometric mean

It discourages a very weak component from being hidden by a strong one. A zero component makes the combined score zero. The selected weights are provisional design choices and require validation.

### Q18 Does detection confidence affect quality

No. It is preserved for traceability, but quality_score does not consume it. A real-photo regression changes detector confidence and verifies unchanged quality.

### Q19 Why do some rejected faces have quality zero

Cheap rejection avoids landmark inference, so pose is unavailable. The current score gives zero when pose is missing. The explicit rejection reasons explain the decision; zero should not be interpreted as measured certainty that every image property is bad.

### Q20 Can noise or a printed photograph pass the quality checks

Yes. Noise can increase edge energy, and a sharp photograph of a face can satisfy these gates. This module has no liveness or dedicated spoof classifier.

### Q21 Does SG02 classify masks or occlusion

No dedicated classifier is present. Occlusion may cause poor landmarks or geometry and trigger rejection, but an accepted face can still be occluded or fail recognition.

### Q22 Why keep reasons rather than only an accept flag

Reasons make failures explainable, support threshold studies, help SG01/camera debugging and distinguish image problems from unavailable inputs. Multiple reasons can apply to the same face.

## 9 Questions about landmarks pose and alignment

### Q23 Why YuNet for landmarks

The pinned model provides five facial landmarks through OpenCV and is lightweight at 232589 bytes. It fits the existing CPU implementation. This is a feasibility choice supported by working evidence, not proof of superiority on Jetson.

### Q24 Why run landmarks again if SG01 detects faces

The frozen input contains boxes and scores, not landmarks. SG02 owns its landmark dependency and estimates points in a contextual region around each source box. This keeps module ownership independent.

### Q25 How do you avoid using a nearby person's face

Landmark candidate boxes must overlap the supplied SG01 box by the configured minimum IoU. The best overlap is selected before confidence. This reduces substitution risk but does not eliminate detector or association errors.

### Q26 Which five landmarks are used

Image-left eye, image-right eye, nose, image-left mouth corner and image-right mouth corner. Ordering must remain consistent with the template and generic 3D model.

### Q27 How is head pose estimated

OpenCV SQPnP fits generic 3D eye/nose/mouth points to their observed 2D projections using a camera matrix. Rotation is converted to yaw, pitch and roll, and reprojection error measures consistency.

### Q28 What do yaw pitch and roll mean

Yaw is a left/right head turn, pitch is up/down tilt and roll is in-plane tilt. The implementation's axis signs follow its chosen OpenCV geometry convention; gates use absolute values.

### Q29 Is estimated pose ground truth

No. Generic head shape, five landmarks and assumed intrinsics are approximate. Physical head-turn labels and camera calibration are needed to measure pose accuracy.

### Q30 What camera intrinsics are assumed

Without a configured camera matrix, focal length equals the larger image dimension and the principal point is the image center. These are modeling assumptions and can bias pose.

### Q31 What is reprojection error

It is the RMS distance between measured landmarks and projections of the fitted 3D points, divided by inter-eye distance. Normalizing by eye distance expresses error relative to face scale.

### Q32 Why did two front photos fail pitch

Their generic-model pitch estimates exceeded 35 degrees even though the filenames say Front. There are no calibrated angle labels to determine whether the estimate or input pose caused the failure. This is a documented limitation to investigate.

### Q33 What does similarity alignment change

It estimates rotation, uniform scale and translation so the five landmarks approach a fixed template. It avoids arbitrary perspective deformation and produces a consistent face location for recognition.

### Q34 Is alignment the same as frontalization

No. A 2D similarity warp cannot reconstruct the hidden side of a face or undo large out-of-plane rotation. Pose filtering and alignment solve related but different problems.

### Q35 How is the affine transform fitted

The code centers source/template points, computes their cross-covariance, uses SVD with a reflection correction, derives a uniform scale and translation, then checks the landmark residual before warping.

### Q36 What backup alternatives are available

The implemented basic gate/resize baseline provides cheap partial functionality. MediaPipe's denser face landmark task is a researched geometry alternative. Only the basic baseline and the two blur settings have measured results in this package.

## 10 Questions about normalization and code

### Q37 Why 112 by 112 output

It follows the current SG03 recognition-input assumption. Output size and tensor normalization are configurable; confirm the actual SG03 model rather than assuming every recognizer uses this format.

### Q38 Why convert BGR to RGB

OpenCV frames are BGR, while the current recognition contract expects RGB. Swapped channels change the recognizer input even when the displayed image seems plausible.

### Q39 What does CHW mean

Channel first, then height, then width. The tensor has shape [3,112,112]. The aligned uint8 image is HWC [112,112,3]. A batch dimension would be added by the recognition consumer if required.

### Q40 What is the normalization formula

For each RGB channel, subtract 127.5 and divide by 127.5 in float32. Pixel 0 maps to -1 and 255 maps to 1. The output is contiguous float32 CHW.

### Q41 How do we verify normalized output

Reload saved RGB and tensor artifacts with pickle disabled, check shape/dtype/finiteness, compute the expected tensor independently and compare values. The IPC consumer also independently replays the emitted affine warp against the source image.

### Q42 Does SG02 alter the source image

The quality path reads it without drawing or overwriting. Regression and experiment checks compare source pixels before and after processing. Visual overlays are created on a copy for review.

### Q43 Why retain original and integer crop boxes

The detector box may be fractional. Floor/ceil creates an integer array slice, but the original fractional width and height still determine the size gate. Retaining both supports exact traceability.

### Q44 What happens when landmarks or alignment fail

The observation is rejected with landmarks_unavailable, pose_unreliable or alignment_unreliable as appropriate. No aligned/tensor artifact is published as if it were valid.

## 11 Questions about the interface and processes

### Q45 What enters the module

A versioned SG01 JSON message with stream/frame/time, immutable original BGR frame descriptor, original-coordinate boxes, detector confidence and detector metadata. The schema and semantic checks validate it before processing.

### Q46 What leaves the module

A versioned SG02 JSON message with decisions and diagnostics for every input face. Accepted outputs reference normalized files; rejected outputs retain explicit reasons and null normalized artifacts.

### Q47 Why not send pixels inside JSON

Pixel/tensor arrays are large and expensive to serialize as text. Small descriptors reference local immutable .npy files. The tradeoff is that both processes need shared file access and must honor expiry.

### Q48 Is this OS shared memory on Windows

It is shared file storage in a configured directory, commonly temporary storage on Windows and /dev/shm on Linux. It is not a claim of a named Windows shared-memory segment or guaranteed zero-copy transfer.

### Q49 What if a source frame is missing or expired

The envelope reports frame_unavailable and each source face gets source_frame_unavailable. This is an upstream lifetime/input error, distinct from rejecting a visible image because of blur or pose.

### Q50 What happens when there are no faces

The frame still produces a valid message with an empty faces array. Empty output is an expected state and does not imply a crash.

### Q51 How are duplicate or out of order messages handled

The serving CLI tracks frame ID and timestamp per stream and raises on non-increasing observations. Input gaps are reported. These checks are distinct from the stateless image-processing function.

### Q52 Can PUB SUB guarantee every frame arrives

No. Startup and backlog may drop messages, and queued descriptors may expire. Start consumers before producers and monitor gaps. Deterministic checks use PUSH/PULL with bounded timeouts.

### Q53 How long do artifacts live

Live mode defaults to a two-second lease. Consumers must load before expiry. The evaluation replay archives artifacts explicitly within quotas so later inspection is reproducible; archive success does not prove live-lease throughput.

### Q54 How is storage bounded

The default artifact store limits 4096 files and 256 MiB per run/session. A complete output frame is reserved before writing, then receives a common lease. Oversized frames fail explicitly; archives must be managed between runs.

## 12 Questions about evidence and experiments

### Q55 What exactly was tested

The saved photo experiment covers 60 originals and 80 correlated diagnostic transformations; 25 correctness tests and a 60-frame process replay also passed. The separate classroom run samples 180 frames and processes 6449 repeated face observations; Standard accepts 1364 and rejects 5085. Every accepted tensor is checked. The video directly exercises QualityProcessor; V1 artifact transport is checked separately by IPC. These counts overlap source data and must not be pooled as independent samples.

### Q56 What do 80 successful probes prove

The chosen severe transformations produced their expected configured rejection reason. They do not establish natural-blur accuracy, real pose accuracy, classroom generalization or independence of samples.

### Q57 Why propagate boxes in controlled tests

To prevent a degraded image's detector miss from hiding SG02 behavior. The source boxes come from real detection, are adjusted for scaling, and quality/landmark processing stays real. This is a controlled upstream fixture.

### Q58 Are all 60 originals usable ground truth

No. They have person/view filename labels, not independent quality judgments. We report decisions and reason counts rather than calling the acceptance rate accuracy.

### Q59 Why not pick blur 30 because it accepts more

It admitted three additional original observations, but there are no manual usability labels to decide whether those are useful gains or false accepts. The Standard profile remains the baseline pending validation.

### Q60 Is the fallback better because it passes 53 photos

No. It bypasses landmark, pose and alignment checks. Higher coverage can include unsuitable inputs. A fair decision requires labeled quality and downstream recognition results as well as runtime.

### Q61 What accuracy metrics should be measured next

False acceptance of unusable faces, false rejection of usable faces, accepted-output precision, coverage, reason-level performance and SG03 results on fixed held-out probes. Use clear denominators and report uncertain labels separately.

### Q62 How do we avoid data leakage

Separate development and evaluation by person/session where feasible. Keep adjacent frames and all transformations of one photo in the same split. Freeze thresholds before the held-out run.

### Q63 Is the measured processing time end to end

No. SG02 frame time ends after processing/storage and excludes capture/detection, recognition, tracking, attendance, display and network delay. Camera-to-attendance latency needs a separate measurement.

### Q64 What additional data is most valuable

The supplied classroom footage is now available and sampled video evidence is prepared. Next obtain independent usability labels, camera/pose calibration and an independently recorded session. Multiple extracts of this recording do not create independent people or sessions. Label the provided blank crop sheet before evaluating false accepts/rejects; the data plan gives the protocol.

## 13 Questions about deployment and teamwork

### Q65 Does this use the GPU or TensorRT

The tested SG02 runs OpenCV/NumPy native CPU operations. No SG02 GPU acceleration, TensorRT engine or target speed improvement was executed or measured here.

### Q66 Does Jetson deployment require CUDA or PyTorch for SG02

Not for this CPU implementation. It needs compatible OpenCV DNN/FaceDetectorYN/SQPnP, NumPy, pyzmq and jsonschema. Other subgroups may require CUDA/PyTorch; record target versions where actually needed.

### Q67 What does the laptop camera test prove

Index 0 returned three 640 by 480 frames through Windows DirectShow. It proves a PC capture path at that moment, not Jetson camera integration or face-recognition performance.

### Q68 What must SG06 supply

Actual Jetson boot/model/storage, JetPack/Ubuntu and development-stack versions, power/cooling details, successful target camera acquisition and current blockers. Use documentation/DATA_AND_READINESS_GAPS.md for the SG02 target checklist; the local embedded_sg6 template is an additional aid.

### Q69 What is missing from GitHub evidence

The repository and board were verified in the browser. SG02 source, guides and aggregate results were subsequently published to its existing sg2-face-quality branch as abdulrehman543778. The observed SG02 board card was Todo and unassigned; actual owners, status and genuine coordination records still need team follow-up. Real paired SG03 impact and physical Jetson readiness remain unverified. Main and other subgroup branches were not edited.

### Q70 What if internet or camera fails during evaluation

Use the already-prepared offline photo/video viewers, saved measurements, archived inputs/outputs and logs. Keep the model locally. Report a camera failure explicitly and use a video/saved-input fallback without relabeling it as live capture.

### Q71 What should each student be able to explain

Trace one input through crop, basic rejection, landmarks, pose, quality, alignment, tensor creation and the output contract. Explain the comparison and one failure case, and identify personal contributions using actual evidence.

### Q72 What is the next engineering decision

Keep the reproducible standard baseline, collect representative labeled classroom data, test pose/calibration alternatives and validate the actual SG01/SG03 handoff on Jetson. Change thresholds only when measured tradeoffs justify it.

## 14 Evidence locations and references

Current evidence is under evaluation/results/run-20261024-132450. It includes summary.json, measurements.csv, manifest.json, sg1.jsonl, sg2.jsonl, immutable frame files, accepted RGB/tensor files and review previews. unit_tests.json and unit_tests.log contain the correctness suite. ipc_latest.json points to the current three-process report. camera_probe_0.log records the three-frame PC capture probe.

OPEN_ALL.cmd opens the viewer, PDF guides, project folder and key source files in VS Code. RUN_EVALUATION.cmd creates a fresh timestamped run; earlier evidence is retained. RUN_IPC_DEMO.cmd verifies current saved inputs without collecting new data. LIVE_CAMERA.cmd opens the actual camera until Q or Escape; it does not record video or identify students. For a supplied video, run .venv/Scripts/python.exe evaluation/live_demo.py --video with the video path.

The current classroom summary is documentation/SG02_Video_Results.json and its comparison CSV. SG02_Classroom_Video_Report.pdf explains the 180-frame selection, verified frame/tensor checks and four unreadable trailing index entries. Private previews and diagnostics are under evaluation/results/video-20261024-174801. The video is sampled processing, not an end-to-end FPS or identity result.

Primary requirement sources are the supplied CS477 Midterm Project Evaluation PDF, pages 1 and 2, and CS477 SEECS CV Face Off 2026 Project Guide, pages 2, 4 through 7. These define the rubric, SG02 boundary, interface practice and integration roadmap.

Technical references checked 24 October 2026:

- OpenCV 4.12 DNN based face detection tutorial: https://docs.opencv.org/4.12.0/d0/dd4/tutorial_dnn_face.html
- OpenCV 4.12 pose computation documentation: https://docs.opencv.org/4.12.0/d5/d1f/calib3d_solvePnP.html
- Official MediaPipe Face Landmarker Python guide: https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker/python
- Pinned YuNet model source and checksum: modules/sg2_face_quality/sg2_face_quality/model.py and assets/model.source.json. The model license is packaged with SG02.

External tutorial benchmark figures are not used as measurements of this project. The measured model is the pinned March 2023 asset; newer upstream model defaults were not substituted during this preparation.

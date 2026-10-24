# Data and readiness needed for SG02

Prepared 24 October 2026 for the Week 8 evaluation expected on 28 October 2026.

The supplied photo database has 60 photos, 20 filename person labels and three views each. Classroom videos were also present beside the SG02 folders and were missed in the earlier data check. The busy 15-minute clip is now tested on 180 uniformly sampled frames: 6449 repeated face observations, 1364 accepted and 5085 rejected by Standard. Existing classroom footage is available; manual usability/pose labels and an independent session remain gaps. These decisions do not establish recognition, attendance or Jetson accuracy/performance.

## Highest priority before evaluation

1. Review the completed classroom-video viewer using OPEN_VIDEO_RESULTS.cmd. It provides twelve fixed, uniformly chosen moments with original face crops, decisions and aligned outputs. The full recording and 60-minute extract appear related to the same classroom session; do not count their frames as independent sessions. Use the existing footage to select a varied labeling pilot before asking for more copies of the recording.
2. Capture a second session for at least 5 to 10 students, ideally on a different day, with normal classroom lighting, glasses where normally worn and a different camera position. Add several sharp frontal and moderate-angle views rather than only near-profile views. Use original, unfiltered files. Exact duplicates and augmented copies do not add independent evidence.
3. Create manual SG02 usability labels on approximately 100 to 200 varied face crops from the clips. This is a suggested pilot size, not a guarantee of statistical adequacy. Label usable, reject or uncertain, with blur, size, illumination, pose, occlusion and other reasons. Ask a second rater to label at least 25 percent and resolve disagreements. Do not define ground truth solely by whether the current threshold accepts the crop.
4. Ask SG6 for actual Jetson evidence: boot/model/RAM, storage, JetPack and Ubuntu versions, Python/Git/OpenCV, any required CUDA/PyTorch versions, connected camera, and a short successful capture log. A PC webcam result does not fill this gap.
5. Review the existing SG02 task and the shared evidence with the team. Authenticated browser access to the private repository and live board was verified on 24 October 2026. The SG02 card is Todo with no assignee; the local examples/statistics/parameter comparison are ready, while real SG03 recognition-impact evidence and named ownership need follow-up. SG02 source, guides and aggregate photo results were subsequently published to sg2-face-quality under user authorization; board ownership/status was not edited. See GITHUB_AND_TEAM_HANDOFF.md for the evidence needed from SG01, SG03 and SG06.

## What video should contain

Save the original resolution, FPS, codec, duration and camera distance. Keep a list of recording session IDs, approximate row positions and lighting conditions. Avoid sending the video through a messaging app that reduces its resolution. Do not add artificial sharpening or beauty filters.

Suggested clips are normal light, dim light, strong backlight, natural movement, moderate head turns, glasses/partial occlusion, and a crowded multi-face view. Include empty frames to check empty output and several small distant faces to expose detail limits. Reserve at least one complete recording session for evaluation; do not adjust thresholds on that session.

For SG02 alone, a known person's name is not required to judge image usability. For SG03 recognition experiments, use independently collected reference and probe sessions with verified person labels; include consenting non-enrolled people to test UNKNOWN rejection. Tracking and attendance need temporal ground truth, continuous video and verified presence intervals from SG4 and SG5. No identity or attendance accuracy is measured by this SG02 package.

## Suggested labeling file

Use the blank sheet `evaluation/results/video-20261024-174801/quality_labels_to_complete.csv` for the twelve selected classroom moments, or the generic `datasets/quality_labels_template.csv`. Algorithm decisions are not prefilled into the manual label fields. Each record should identify a session, frame time, crop box in original pixels, manual decision, reasons and rater. Person labels are optional for SG02 but useful for splitting data. Keep originals unchanged and save crop coordinates separately. Use uncertain labels for ambiguous examples and report how they are handled.

Split by person and recording session where feasible. Keep neighboring video frames and all augmentations of a source in the same split. Tune on development data, freeze the configuration, then evaluate once on held-out recordings. Report sample counts for both unique people and face observations; correlated video frames are not independent people.

## Metrics that need these labels

- False accept rate: manually unusable faces accepted divided by all manually unusable faces.
- False reject rate: manually usable faces rejected divided by all manually usable faces.
- Precision of accepted output: manually usable accepted faces divided by all accepted faces.
- Coverage: accepted faces divided by all detected face observations. This alone is not accuracy.
- Reason-level recall, per-view/per-lighting breakdown and failures to detect any face.
- SG03 recognition performance before and after SG02 on fixed references and probes. Include both recognition accuracy among accepted probes and overall coverage, so excessive rejection cannot hide failures.
- Median and p95 module latency, memory, temperature and power on the actual Jetson under sustained multi-face workload. Measure end-to-end latency separately.

## Improvements to investigate

The current generic five-point pose estimate is sensitive to assumed camera intrinsics, face proportions and landmark errors. Calibrate the intended camera, obtain physical head-turn labels or calibrated sequences, and compare with a denser landmark alternative before changing the pose limits. Filename Left and Right labels are not measured yaw angles.

Laplacian variance is affected by resolution, texture, noise and sharpening. The existing implementation downsamples large ROIs to a 256-pixel maximum side for the blur measurement, while retaining original pixels for size, exposure and alignment. Compare Standard blur 80 and Camera tolerant blur 30 using manual labels. A lower threshold may admit more blurred faces; it is not automatically an improvement.

The implemented basic-gates-and-resize backup is faster but does not correct pose or rotation. MediaPipe Face Landmarker is a researched alternative for denser geometry; it has not been installed or benchmarked here. Neither approach should be claimed superior without the intended hardware and labeled comparison. Dedicated occlusion, spoof/liveness and mask handling remain future work.

## Four day preparation plan

### 24 October

Read the evaluation guide, run the saved-input demo and tests, inspect accepted and rejected examples, and agree on SG02 boundaries. Review the existing SG02 board task and request the SG6 hardware evidence.

### 25 October

Label a pilot set from the supplied classroom video; the private blank labeling sheet is in the current video run. Capture an additional independent session and photos if feasible. Both subgroup members should trace the input, rejection, pose, alignment and normalization code.

### 26 October

Use development labels to compare settings; preserve original baseline results. Freeze the selected configuration and run a held-out recording. Coordinate SG1/SG3 interface examples and record actual team decisions.

### 27 October

Rehearse the seven-minute demonstration on battery and mains power, verify launchers offline, open the real project board and Jetson evidence, and prepare a copied backup of code, model, reports and saved inputs. Each student should answer the guide questions independently.

### 28 October

Present reproducible PC module evidence, comparative rationale and limitations. Demonstrate team repository and target readiness using actual records. State remaining blockers and next steps explicitly.

## Collection and access

Keep student photos, videos, embeddings and attendance data out of public Git. Obtain the necessary permission for classroom recording and restrict sharing to the project participants and evaluator. This project serves evidence on localhost only and does not upload the database.

## Current classroom-video evidence

OPEN_VIDEO_RESULTS.cmd opens the saved video evidence without rerunning inference. RUN_VIDEO_EVALUATION.cmd samples 180 frames across the busy clip; use a supplied path argument if the original video is stored elsewhere. The new source stays separate from the 60-photo, 80-control and 60-frame IPC evidence. See SG02_Classroom_Video_Report.pdf and SG02_Video_Results.json for complete scope, timings, endpoint failure/fix and limitations. Raw video, face crops, diagnostics, tensors and the labeling sheet remain local.


## Camera recovery extension - 24 October 2026

Open `OPEN_CAMERA_RECOVERY.cmd` for the latest before/after classroom evidence. The Standard processor remains the baseline. The opt-in `classroom-recovery-v1` processor adds alignment before pose gating, contextual/enlarged/CLAHE/rotated landmark retries, bounded exposure gamma, original-pixel safeguards and clearly labeled rejected alignment previews. It also explicitly expands provisional yaw/pitch/roll limits to 60/50/85 degrees; this is not learned calibration or a claim of improved accuracy.

On the same 180 frames and 6,449 original boxes, Standard accepted 1,364 and recovery accepts 2,340: 977 previous rejects pass and one previous accept fails the added geometry checks. All 2,340 accepted tensors and their warp/gamma transformations were verified. The complete current suite has 35 tests (the prior 25 plus 10 recovery checks), all passing. A separate 12-moment tiled-detector pilot has 477 hypotheses versus 427 baseline boxes, with 50 additional candidates and 17 additional candidates passing recovery; these are not labeled true positives and are not pooled with the paired quality counts.

`documentation/SG02_Camera_Recovery_and_Alignment.pdf` and its Markdown explain all rejection reasons, the algorithms and why they are used, additional evaluation answers, experimental limits and data/team dependencies. Aggregate evidence is in `documentation/SG02_Recovery_Results.json` and `SG02_Recovery_Comparison.csv`. The original four PDF guides remain point-in-time Standard/video-baseline evidence; use this supplement for the new profile and current 35-test suite.

Run `RUN_CAMERA_RECOVERY.cmd` to reproduce the paired experiment using the existing complete baseline and the same private video. The real SG02 CLI supports `--camera-recovery` for `serve`/`process`; `evaluation/live_demo.py` supports `--recovery` and optional `--tiled`. Default CLI behavior stays Standard. Tiled detection is a helper for SG01 coordination, not a replacement of another subgroup's implementation. The saved viewer opens no camera.

Similarity alignment corrects roll, position and scale; moderate yaw/pitch are tolerated only if visible landmark geometry and pose checks pass. Hidden features, severe blur, clipping and faces under 32 native pixels are not reconstructed. Gamma is a recorded photometric step in addition to the geometric warp. Real SG03 recognition benefit, manual quality/detection labels, calibrated camera intrinsics, independent-session testing and actual Jetson latency remain pending.

## Final dataset and matching check - 24 October 2026

The fixed naming quota is retired at the user's request. The objective is correct enrolled identities with uncertainty left Unknown, measured by correct names, wrong names and coverage separately. The prototype is ready to demonstrate on the laptop; independent-session accuracy and physical Jetson readiness remain unmeasured.

The original database has 60 photos / 20 identities. The user supplied 31 named development labels: 15 match original database names and 16 add enrollment identities, yielding a 36-identity expanded gallery. The remaining nine development observations are displayed as Unnamed 1-9. Later-frame Unnamed numbers are observation aliases, not cross-frame identity links. The user cannot name further evaluation faces; this limitation is recorded and no further labeling is required for this handoff.

Three real models ran: MobileFaceNet, OpenCV SFace and ResNet50 W600K. MobileFaceNet/SFace compare seven preprocessing variants and two scoring rules; ResNet50 compares resize/similarity and two rules (32 settings per gallery). Original-photo leave-one-image-out best correct counts are 29/60, 51/60 and 56/60 respectively, with zero wrong names in those settings; three probes lacked alignment. Other views of the same enrolled person remain in the gallery, so this is not unseen-person accuracy. At fixed starting thresholds, the best original-gallery classroom settings correctly name 0/15, 6/15 and 5/15 enrolled people, respectively, with zero wrong assignments among the 31 named labels in those settings.

Exploratory calibration selects ResNet50 similarity / centroid, threshold 0.20, margin 0.00 from 1,536 trials using the same development labels: 11/15 enrolled people correctly named, four enrolled people Unknown, 16 correctly rejected unenrolled people, zero observed wrong assignments among 31 named labels. Nine Unnamed observations are unscored; 12 emitted names do not mean 12 verified correct. The operating point is review-only and does not replace production defaults. A zero-error development selection is not a future false-match guarantee.

The separate 42-observation later frame has no human identity labels. The expanded gallery emits at most 18 default-setting names or 28 exploratory calibrated candidates; correctness cannot be scored. These counts are not targets or verified attendance. All 46 correctness/regression tests pass. Model weights, recordings, photos, labels, embeddings and per-person predictions stay local.

Open OPEN_CAMERA_RECOVERY.cmd for paired alignment/quality, OPEN_MATCHING_RESULTS.cmd for database comparison and OPEN_IDENTITY_REVIEW.cmd for the saved name review. Read SG02_Camera_Recovery_and_Alignment.pdf for current algorithms, results and evaluation answers. The four older guides remain point-in-time baseline documents. Anonymous details: SG02_Dataset_Check.json, SG02_Matching_Calibration.json and SG02_Matching_Comparison_Summary.json.

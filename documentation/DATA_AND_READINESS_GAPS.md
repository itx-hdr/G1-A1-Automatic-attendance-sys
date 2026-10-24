# Data and readiness needed for SG02

Prepared 24 October 2026 for the Week 8 evaluation expected on 28 October 2026.

The supplied database is sufficient for a reproducible saved-photo SG02 demonstration. It contains 60 photos with filename labels for 20 students and three views each. It is not sufficient to validate classroom quality decisions, recognition accuracy, attendance accuracy or Jetson performance. The following collection work would make the project stronger.

## Highest priority before evaluation

1. Record two short classroom clips, about 30 to 60 seconds each, using the intended camera position and resolution. Include several consenting students in the near, middle and far rows. In one clip, keep normal classroom behavior; in the other, include gentle head turns, walking, speaking and temporary occlusion. Keep the original video files and capture metadata. These clips test actual face size, blur, lighting and multi-face conditions; a slideshow of enrollment photos cannot replace them.
2. Capture a second session for at least 5 to 10 students, ideally on a different day, with normal classroom lighting, glasses where normally worn and a different camera position. Add several sharp frontal and moderate-angle views rather than only near-profile views. Use original, unfiltered files. Exact duplicates and augmented copies do not add independent evidence.
3. Create manual SG02 usability labels on approximately 100 to 200 varied face crops from the clips. This is a suggested pilot size, not a guarantee of statistical adequacy. Label usable, reject or uncertain, with blur, size, illumination, pose, occlusion and other reasons. Ask a second rater to label at least 25 percent and resolve disagreements. Do not define ground truth solely by whether the current threshold accepts the crop.
4. Ask SG6 for actual Jetson evidence: boot/model/RAM, storage, JetPack and Ubuntu versions, Python/Git/OpenCV, any required CUDA/PyTorch versions, connected camera, and a short successful capture log. A PC webcam result does not fill this gap.
5. Review the existing SG02 task and the shared evidence with the team. Authenticated browser access to the private repository and live board was verified on 24 October 2026. The SG02 card is Todo with no assignee; the local examples/statistics/parameter comparison are ready, while real SG03 recognition-impact evidence and named ownership need follow-up. GitHub was left unchanged. See GITHUB_AND_TEAM_HANDOFF.md for the evidence needed from SG01, SG03 and SG06.

## What video should contain

Save the original resolution, FPS, codec, duration and camera distance. Keep a list of recording session IDs, approximate row positions and lighting conditions. Avoid sending the video through a messaging app that reduces its resolution. Do not add artificial sharpening or beauty filters.

Suggested clips are normal light, dim light, strong backlight, natural movement, moderate head turns, glasses/partial occlusion, and a crowded multi-face view. Include empty frames to check empty output and several small distant faces to expose detail limits. Reserve at least one complete recording session for evaluation; do not adjust thresholds on that session.

For SG02 alone, a known person's name is not required to judge image usability. For SG03 recognition experiments, use independently collected reference and probe sessions with verified person labels; include consenting non-enrolled people to test UNKNOWN rejection. Tracking and attendance need temporal ground truth, continuous video and verified presence intervals from SG4 and SG5. No identity or attendance accuracy is measured by this SG02 package.

## Suggested labeling file

Use `datasets/quality_labels_template.csv`. Each record should identify a session, frame time, crop box in original pixels, manual decision, reasons and rater. Person labels are optional for SG02 but useful for splitting data. Keep originals unchanged and save crop coordinates separately. Use uncertain labels for ambiguous examples and report how they are handled.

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

Capture representative classroom video and additional independent photos. Label a pilot set. Both subgroup members should trace the input, rejection, pose, alignment and normalization code.

### 26 October

Use development labels to compare settings; preserve original baseline results. Freeze the selected configuration and run a held-out recording. Coordinate SG1/SG3 interface examples and record actual team decisions.

### 27 October

Rehearse the seven-minute demonstration on battery and mains power, verify launchers offline, open the real project board and Jetson evidence, and prepare a copied backup of code, model, reports and saved inputs. Each student should answer the guide questions independently.

### 28 October

Present reproducible PC module evidence, comparative rationale and limitations. Demonstrate team repository and target readiness using actual records. State remaining blockers and next steps explicitly.

## Collection and access

Keep student photos, videos, embeddings and attendance data out of public Git. Obtain the necessary permission for classroom recording and restrict sharing to the project participants and evaluator. This project serves evidence on localhost only and does not upload the database.

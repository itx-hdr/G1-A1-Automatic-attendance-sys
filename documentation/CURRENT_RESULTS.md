# Current Week 8 SG02 results

Date: 24 October 2026. Platform: Windows CPU. Python 3.12.14, OpenCV package 4.12.0.88, NumPy 2.2.6, two OpenCV threads. Pinned model: March 2023 YuNet, SHA256 8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4.

The 60 original student photos yielded 60 detected faces. Standard SG02 accepted 16 and rejected 44. Front/Left/Right acceptance was 15/1/0 out of 20 each. Reasons overlap: pose_unreliable 34, pose_yaw 33, pose_pitch 12, pose_roll 9 and blur 7. Three Front photos failed blur; two failed the approximate pitch gate. These are configured decisions without manual usability or physical pose ground truth.

All 80 severe controls produced their expected reason: 20 Gaussian blur, 20 underexposed, 20 overexposed, 20 too small. Controls use the same 20 front originals with propagated real boxes; they are diagnostic and correlated, not held-out accuracy data. Basic processing does not use names.

The fixed blur 30 alternative accepted 19 of 60. The implemented basic-gates-and-resize backup passed 53, omitting pose and geometric alignment. Standard remains the selected baseline pending labeled validation. Single-run process_face means were 54.26 ms Standard, 45.78 ms blur 30 and 2.54 ms backup; sequential timings have no uncertainty estimate and should not imply a stable small speed difference. Full SG02 frame mean/median/p95 were 81.9/76.8/115.1 ms, including input load/validation and artifact writing, excluding detector, recognition and GUI.

All 25 unit and regression tests passed with zero skips/errors/failures. They include geometry, native small-face evidence, color/normalization, storage limits/lifetimes, schema invariants, input failures, mock transport and supplied-photo real-model regressions. The retired Lena portrait tests were replaced; that fixture was not downloaded or run. A separate three-process replay passed 60 frames/60 face observations and verified all 16 accepted tensors, source warps, descriptors and unique paths. It uses archived files, real SG02, a demo detector replay and a validating consumer; no SG03 recognition is executed.

The Windows camera probe opened index 0 using DirectShow and decoded three frames at 640 by 480. No camera video is saved by the live viewer. This is PC acquisition evidence only. No Jetson or GPU run, classroom quality accuracy, recognition accuracy, spoof resistance or attendance accuracy is measured.

Evidence: `evaluation/results/latest.json` points to the current run; the run contains summary.json, measurements.csv, manifest.json, sg1.jsonl, sg2.jsonl, source snapshots, normalized artifacts and previews. `unit_tests.json`, `unit_tests.log`, `ipc_latest.json` and `camera_probe_0.log` record separate checks.

One initial local viewer launch returned an empty HTTP response because pythonw has no stderr and the standard HTTP request logger attempted to use it. The handler now explicitly suppresses console logging; HTTP and browser inspection were repeated successfully. A read-only attempt to obtain the inherited team's main repository returned Repository not found. The source supplied on disk was used; no remote source or board was modified.

The evaluation guide and separate data/readiness plan define next experiments: independent classroom video, manual usability labels, camera calibration and pose validation, real neighboring modules, target profiling and actual GitHub/SG06 evidence. No old historical measurements are pooled with this run.

## Read only repository verification later on 24 October 2026

Authenticated browser access resolved the repository-reading blocker. Main commit 42da6149e46c3b6df822bf87c5d6d0ebc4431376 was downloaded as a local source snapshot; all SG02 production files match it. SG01/SG02 and SG02/SG03 schemas match as JSON, and SG03 normalization agrees with the SG02 output. The SG02 board task is Todo with no assignee; the focused handoff document records its required evidence and the support needed from SG01, SG03 and SG06. Only documentation/static inspection occurred in this update; no model, video, camera or hardware benchmarks were rerun. All earlier execution counts remain point-in-time evidence. GitHub was not modified.

## Aggregate results publication later on 24 October 2026

After the initial read-only review, the user authorized SG02-only publication and requested results too. [Aggregate results JSON](SG02_Results_Summary.json) contains the measured counts, per-view decisions, overlapping reasons, correlated controls, configuration, timing, environment, 25-test outcome and 60-frame process-check outcome. [Comparison CSV](SG02_Results_Comparison.csv) provides the three measured approaches in a portable table. These are exports of the existing saved run, not new experiments. Student identifiers, individual face coordinates/landmarks, photos, crops, tensors and raw per-person records remain local.

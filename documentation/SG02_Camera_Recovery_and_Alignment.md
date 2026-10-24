# SG02 Camera Recovery and Alignment

Fixed classroom camera | Real video comparison | 24 October 2026

## 1 What the original red boxes meant

A red box with pose_yaw, pose_pitch, pose_roll or another reason is a detected face that SG02 rejected. A missed detection has no face box. The earlier viewer showed no aligned output for a rejection because the inherited processor gated pose before calling alignment. That did not mean alignment had been attempted and failed.

This extension adds an opt-in camera recovery processor, a separate multi-scale detection adapter, a paired experiment and an interactive before/after viewer. The original Standard processor and saved results remain the baseline. The original SG-02 folder is preserved. The new code is in SG-02 (New).

| Paired evidence | Result |
| Identical video samples | 180 frames from the same 15-minute classroom extract |
| Same original-coordinate face boxes | 6449 repeated observations |
| Original Standard | 1364 accepted; 5085 rejected |
| Camera recovery | 2340 accepted; 4109 rejected |
| Previous rejects now accepted | 977 |
| Previous accepts now rejected | 1 by added geometry/coverage checks |
| Verified accepted RGB/tensors | 2340 |
| Accepted with bounded gamma | 16 |
| Alignment previews, including rejections | 3331 |
| Recovery milestone suite | 35 passed; 0 failures/errors/skips (current matching/labeling suite has 46) |

These are provisional quality decisions, not independently labeled usability, detection recall or recognition accuracy. The profile was developed after observing failures in this same session; this is an exploratory development comparison, not a held-out test. Observations repeat the same people and must not be counted as unique students. The recovery milestone's 35 checks include the earlier 25 plus 10 new checks, not 35 additional independent tests.

[PAGEBREAK]

## 2 Alignment and the fixed camera angle

### Alignment now happens before the final pose decision

Five visible landmarks define an SVD similarity transform to the ArcFace-style template. It corrects in-plane rotation (roll), translation and scale, then warps ORIGINAL frame pixels to 112 by 112 RGB. Accepted output is normalized to contiguous float32 CHW using (RGB - 127.5) / 127.5. Fit residual must be at most 12 pixels; the central face region must map at least 98% to real source pixels. Degenerate, swapped or off-face landmarks fail validation.

Yaw and pitch are out-of-plane rotations. A 2D similarity transform does not turn a side profile into a true frontal photograph. Moderate views can still yield usable aligned crops, so the opt-in profile permits approximate yaw up to 60 degrees, pitch up to 50 and roll up to 85. The original limits were 45/35/30. These expanded limits are a POLICY change in addition to new recovery algorithms. They are not camera calibration or proven recognition thresholds. Extreme angles and unreliable SQPnP reprojection remain explicit rejections.

Roll is scored after geometric correction (zero residual roll penalty), rather than penalizing a tilt that the alignment has removed. Yaw and pitch still reduce the quality score. A geometrically possible but rejected alignment is saved only as a diagnostic preview, clearly labeled; it has no emitted SG03 tensor.

### Fixed mount does not mean every head has the same pose

The camera position is fixed, but students turn, look down and become occluded. Moving everyone by one global homography or subtracting one mounting angle does not undo these 3D changes. Intrinsics are still assumed unless the camera matrix is explicitly configured. Collect a checkerboard/ChArUco calibration at the actual resolution, then validate pose and matching quality at near and far seats.

Generative frontalization, face restoration and learned super-resolution are not used. They can produce plausible-looking unseen texture and require separate identity-preservation validation. No hidden eye or cheek is copied, mirrored or invented here. The supplied Front/Left/Right enrollment views may help SG03's gallery, but choosing an identity is SG03's responsibility.

### Which original reasons were cleared on newly accepted observations

| Original reason (overlapping) | Observations now accepted |
| pose_yaw | 659 |
| landmarks_unavailable | 160 |
| pose_pitch | 142 |
| underexposed | 16 |
| pose_unreliable | 1 |

[PAGEBREAK]

## 3 Other failure reasons and the algorithms added

| Failure | Implemented response and why |
| Missing detection | Keep the full960 view and add four overlapping native-detail tiles, each covering 60% of both image axes at max side 1536. YuNet score stays 0.7. Global IoU NMS at 0.35 suppresses duplicate hypotheses. This helps inspect faces lost by global downsampling, at extra CPU cost. Detection integration belongs to SG01. |
| Missing landmarks | Reuse valid actual baseline landmarks in the paired experiment. Otherwise retry native context, enlarged context, luminance CLAHE and plus/minus30-degree rotated inference views. Inverse-map all points to the original frame; require box IoU at least 0.3 and plausible facial geometry to avoid a neighboring face. |
| Under/overexposure | Apply a bounded gamma LUT, exponent 0.6 to 1.6, only when original mean is 25 to 230, gray standard deviation at least 8 and clipping fractions stay within the original limits. Target mean is 90 for dark and 170 for bright input. Original metrics stay in the record; severe clipping or flat noisy darkness stays rejected. |
| Blur | Keep the original native-pixel Laplacian threshold 80. Brightness correction is not allowed to increase the blur score into a pass. No sharpening is presented as recovered detail. Use a sharper later frame or improve exposure, light and camera stability. |
| Too small | Keep at least 32 ORIGINAL pixels on each box axis. Interpolation is allowed for model inference and display only, never for the size/blur evidence. A closer/better lens, camera placement or second camera is required when distant faces remain small for the whole recording. |
| Unreliable pose/alignment | Keep finite-point, landmark geometry, generic pose reprojection (0.12), fit residual, face coverage and quality-score checks. Show the aligned diagnostic if possible, but emit no accepted tensor when any decisive check fails. |
| Occlusion / no facial detail | No model can recover the observed identity texture behind an obstacle from this single view. Retain rejection and wait for a visible observation; coordinate temporal selection with SG04 using real track IDs. No identity tracking was added to SG02. |

### Separate tiled detection pilot

| Pilot measure | Across 12 uniformly selected moments |
| Original baseline boxes | 427 |
| Full view plus tiled hypotheses after NMS | 477 |
| Matched baseline boxes (greedy IoU at least 0.35) | 427 |
| Additional hypotheses | 50 |
| Unmatched baseline boxes | 0 |
| Additional hypotheses passing recovery | 17 |

These pilot counts are separate from the 6449 paired observations. Extra boxes are not verified recovered people; only manual detection boxes can establish true positives, misses and false positives. One-to-one geometric matching is not person identification. The detector wall mean was 2231.1 ms per pilot frame on Windows CPU, not live or Jetson FPS.

[PAGEBREAK]

## 4 What still fails, and how to demonstrate it

| Recovery rejection reason (overlapping) | Repeated observations |
| too_small | 3066 |
| pose_yaw | 652 |
| pose_unreliable | 426 |
| pose_pitch | 42 |
| landmarks_unavailable | 42 |
| underexposed | 27 |
| alignment_unreliable | 7 |

1. Open OPEN_CAMERA_RECOVERY.cmd, or follow Camera recovery and alignment from the original video page. Select Newly accepted by recovery. Show the original crop and the aligned output, with the baseline rejection reason alongside it.
2. Choose Baseline yaw, pitch or roll rejection. Explain which geometry is corrected and which out-of-plane pose is tolerated. Do not describe a 2D crop as a reconstructed frontal face.
3. Choose Exposure correction applied. Show original mean/blur and the gamma value. The original source video and frame pixels are unchanged; only the candidate output is transformed.
4. Choose Rejected with aligned preview. Point out that a visible preview is different from an accepted SG03 tensor. Then choose Too small in original pixels to explain the physical resolution limit.
5. Change Experiment to Detection pilot. Orange boxes show additional tile candidates, separately from quality recovery. State that manually labeled boxes are needed before calling them true missed detections.

### Evaluation questions and answers

Q: Was every red box an undetected face? A: No. A box already means the adapter detected it; the reason describes an SG02 quality rejection. A truly missed face is absent from the box list.

Q: Did we just increase thresholds? A: The moderate-pose policy was explicitly expanded, and algorithms were added for landmark retries, alignment-before-gating, exposure correction and tiled detection. The original size, blur, clipping and fit safeguards remain. More acceptance alone is not proof of improvement.

Q: Does alignment fix yaw and pitch completely? A: No. It standardizes visible facial landmarks. Self-occluded texture is absent, so severe profiles are rejected or require separately validated multi-view/3D methods and SG03 evidence.

Q: Why are some faces still too small although the preview is large? A: The display interpolates pixels. The original box has too few real pixels; a 112-pixel output does not create detail.

Q: Can CLAHE or sharpening fix blur? A: CLAHE helps landmark inference contrast. It does not reverse motion blur or restore a clipped region. Quality uses the unenhanced native blur evidence.

Q: Is it ready for permanent deployment at this camera angle? A: It is a tested exploratory laptop prototype. Collect manual labels and camera calibration, compare fixed development/held-out sessions, measure real SG03 errors and SG06 target latency before selecting a permanent policy.

[PAGEBREAK]

## 5 Reproduction, interfaces and remaining evidence

### Laptop evaluation

```powershell
.\RUN_CAMERA_RECOVERY.cmd
.\OPEN_CAMERA_RECOVERY.cmd
.\RUN_TESTS.cmd
```

The paired runner requires the original completed baseline run and the same video SHA256. It checks all scheduled seeks, source-frame hashes and unchanged input pixels. Every accepted recovery output is independently checked against its original-frame affine warp, its recorded gamma LUT (if any), RGB tensor normalization, dtype, shape, range and contiguity. The 12 display/pilot moments are uniformly selected rather than selected for good outcomes.

### Real SG02 processor, opt-in

```powershell
.\.venv\Scripts\python.exe -m sg2_face_quality process --camera-recovery `
  --input-jsonl INPUT.jsonl --frame-root FRAME_DIR `
  --output OUTPUT.jsonl --profile PROFILE.json
```

The normal CLI continues to use Standard. The recovery flag selects RecoveryProcessor and defaults to classroom_config. V1 input/output fields and RGB/CHW normalization are unchanged; geometry.matrix describes the geometric warp. Bounded gamma is an additional photometric step, documented in the recovery diagnostics/configuration. Schema compatibility and a file-backed corrected-tensor test pass; the separate matching experiment in sections 6-7 measures offline identity behavior, not deployed SG03 service performance. Live demo code also accepts --recovery and optional --tiled; no camera was opened for this saved-video task.

### Code and evidence

- modules/sg2_face_quality/sg2_face_quality/recovery.py: RecoveryProcessor, RetryLandmarks, original-pixel checks, similarity alignment and gamma.
- modules/sg2_face_quality/configs/classroom_recovery.json: explicit moderate-pose tolerances.
- evaluation/classroom_detector.py: tile adapter, original-coordinate mapping and NMS; not the team's SG01 implementation.
- evaluation/camera_recovery_evaluation.py and recovery.html: paired replay, separate detection pilot, verification and viewer.
- evaluation/test_recovery.py: 10 added boundary/geometry/interface checks. The recovery milestone had 35 checks; the complete current suite has 46, including earlier checks.
- documentation/SG02_Recovery_Results.json: aggregates only. Individual diagnostics, crops, source hashes and selected tensors remain local in evaluation/results/recovery-20261024-183529.

Three initial test failures exposed low-contrast fixtures and an overly narrow diagnostic-preview geometry bound. The fixtures/bound were corrected, retaining severe-pose rejection. PROJECT_RECORD.md records the failure and fix; all 35 checks subsequently passed.

Remaining work: manually label detection and quality on development and independent held-out recordings, validate camera intrinsics/pose, measure SG03 false accepts/rejects and recognition impact with original versus corrected crops, and benchmark the chosen configuration on SG06's actual Jetson. Keep adjacent frames together when splitting. For a permanently small or occluded view, improve capture rather than invent pixels.

### Primary technical references checked

- OpenCV4.12 YuNet detection and landmark alignment: https://docs.opencv.org/4.12.0/d0/dd4/tutorial_dnn_face.html
- OpenCV4.12 SQPnP pose/intrinsic requirements: https://docs.opencv.org/4.12.0/d5/d1f/calib3d_solvePnP.html
- OpenCV4.12 CLAHE contrast explanation: https://docs.opencv.org/4.12.0/d5/daf/tutorial_py_histogram_equalization.html

[PAGEBREAK]

## 6 Matching algorithms, dataset and reasonable objective

The fixed naming quota has been retired at the user's request. The practical goal is correct enrolled names, few wrong assignments and explicit Unknown for uncertainty. Measure correct names, wrong names and coverage separately. Do not force a count or claim a development-selected operating point is deployment accuracy.

The original database has 60 photos of 20 people. The user supplied 31 named development labels at frame 754: 15 names already in the database and 16 new names. Original photos plus named development crops give a 36-identity expanded gallery. The nine remaining development observations display Unnamed 1-9. Later-frame Unnamed numbers are observation aliases, not identities linked across frames. The user cannot identify more people in the later frame; that limitation is retained.

### What ran, and why

| Algorithm / model | Purpose and reason |
| MobileFaceNet W600K | Compact reference matching family used by the team's SG03; measures actual downstream impact on CPU. |
| OpenCV SFace | Second independent embedding model; checks whether preprocessing benefit is model-specific. |
| ResNet50 W600K | Larger recognition baseline for difficult view changes; slower CPU experiment, not a Jetson speed claim. |
| Five-landmark similarity | Correct roll, translation and scale using visible landmarks before embedding. Does not reconstruct hidden facial texture. |
| CLAHE / bounded gamma | Compare local contrast and moderate exposure correction; possible artifacts mean improvement must be measured. |
| Mild unsharp contrast | Compare edge-contrast change; cannot recover missing detail or reverse motion blur. |
| Original / flipped embeddings | Average normalized embeddings from two views to compare sensitivity to orientation. |
| Centroid / maximum-view cosine | Compare an identity mean with its best stored view. Maximum-view can help pose variation but also raises false-match opportunity. |
| Top-two margin / Unknown / duplicate guard | Reject ambiguity and prevent one identity being assigned to several boxes in one frame. |

MobileFaceNet and SFace each use seven variants (box resize, similarity, gated recovery, CLAHE, gamma, unsharp, flip ensemble) and two gallery scoring rules. ResNet50 uses box resize and similarity with both rules: 32 settings per gallery. An expensive full ResNet50 variant attempt was stopped and recorded; only the bounded two-variant run is reported complete. Diagnostic alignment can be attempted on original crops at least 24 pixels even when quality gating rejects; this does not emit an accepted SG03 tensor.

MobileFaceNet/ResNet50 use normalized RGB CHW and model-specific 512D vectors. OpenCV SFace receives aligned BGR and applies its internal preprocessing. Embeddings from different models are never mixed. Hash-pinned caches avoid recomputing identical inputs. Names, photos, crops, recordings, vectors and individual predictions remain local.

Sources/licenses: official OpenCV Zoo SFace (Apache 2.0); official InsightFace v0.7 buffalo_sc and buffalo_l weights (noncommercial research terms). Model hashes and exact defaults are in SG02_Matching_Comparison_Summary.json. Primary sources: https://github.com/opencv/opencv_zoo/tree/main/models/face_recognition_sface ; https://github.com/deepinsight/insightface/releases/tag/v0.7 .

[PAGEBREAK]

## 7 What the dataset comparison actually proves

| Model | Photo correct / 60 | Video correct / 15 enrolled | Video wrong / 31 named labels |
| MobileFaceNet | 29 / 60 | 0 / 15 | 0 |
| SFace | 51 / 60 | 6 / 15 | 0 |
| ResNet50 | 56 / 60 | 5 / 15 | 0 |

Photo settings also had zero wrong names and three probes without alignment; remaining probes were Unknown. Each held-out photo is excluded, but other photos of the same person remain in the gallery. These are image-level checks on enrolled people, not unseen-person accuracy. The table reports the best setting separately for each column, not one universal winner. Starting thresholds are MobileFaceNet 0.65, SFace 0.363 and ResNet50 0.45, with margin 0.08; they are not equivalent classroom-calibrated operating points.

### Exploratory calibration, not a production policy

The same 31 named development observations were used to examine 1,536 combinations. The zero-observed-wrong selection is ResNet50 similarity / centroid at cosine 0.20, margin 0.00. It correctly names 11 of the 15 originally enrolled people, leaves four enrolled people Unknown, and correctly rejects the 16 named people absent from the original gallery. Zero wrong assignments were observed among those 31 labels. The nine human-Unnamed observations are unscored: 12 emitted names do not mean 12 verified correct names.

This low threshold was selected on those same labels and is review-only. It does not replace production defaults or establish a future false-match rate. Changing to a larger gallery changes the operating conditions. A reasonable next target is to retain low wrong-assignment rates on independent labeled footage, then improve measured correct-name coverage. No fixed per-frame naming quota applies.

### Separate later frame and remaining limitation

Frame 17596 has 42 detection observations and no human identity labels. The expanded 36-identity gallery produces at most 18 default-setting named predictions; the exploratory point produces 28 candidates. Their correctness cannot be measured. These are not verified attendance or a target. The user cannot provide further names, so no more labels are requested and no identity ground truth is invented. Both frames share one recording; independent-session testing is still required.

### Evaluation questions and answers

Q: Did quality acceptance prove recognition improved? A: No. Show the paired quality results separately, then the original-gallery identity check. Gated recovery was compared alongside simpler alignment and enhancements; it is not assumed to be the best matching setting.

Q: Why not name every visible person? A: Some people were absent from the original gallery; small, blurred or occluded faces remain uncertain. Manual enrollment labels do not prove a later automatic prediction correct. Use Unknown rather than guess.

Q: What can SG02 show in Week 8? A: Running quality/alignment code, original-pixel evidence, paired reasons/results, the V1 handoff, tests, actual model comparisons and honest limits. Real SG01/SG03 services and physical SG06 Jetson evidence are team integration work, not completed by this laptop helper.

Open OPEN_MATCHING_RESULTS.cmd for the comparison and OPEN_IDENTITY_REVIEW.cmd for saved human names/Unnamed aliases. RUN_MATCHING_COMPARISON.cmd reproduces both gallery runs. All 46 correctness tests pass. Anonymous results: SG02_Dataset_Check.json and SG02_Matching_Calibration.json. Final original/expanded run IDs: matching-20261024-193819 / matching-20261024-193917.


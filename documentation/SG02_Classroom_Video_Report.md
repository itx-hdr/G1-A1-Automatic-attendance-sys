# SG02 Classroom Video Evaluation

Real classroom input | Windows CPU | 24 October 2026

## 1 What was tested

The supplied busy 15-minute classroom video was present beside SG02 and was missed in the earlier data check. It is now a real-video SG02 demonstration. The full recording and 60-minute extract were also inspected at sample moments; they appear to come from the same session and are not treated as independent recordings.

| Evidence | Completed result |
| Source | 2560 by 1440, nominal 25 fps |
| Container duration | 900.16 seconds |
| Sampling | 180 uniformly spaced frames across the verified readable clip |
| Actual decoded range | Frame 0 through 22499; about 5.03 seconds between samples |
| Detected face observations | 6449 repeated observations, not unique students |
| Standard decisions | 1364 accepted and 5085 rejected |
| Verified Standard tensors | 1364 accepted outputs |
| Samples with no detection | 0 |
| Review examples | 12 fixed uniformly selected moments, with exact ROI crops |

The demonstration adapter uses the pinned YuNet model at maximum input side 960 and confidence threshold 0.7. It supplies original-coordinate boxes; SG02 reads the original decoded pixels. SG02 runs its real, inherited quality/landmark/pose/alignment code. The footage is not an enrollment slideshow and no identity is inferred.

These are observed decisions without independent usability, detection, pose or identity labels. They do not measure recognition or attendance accuracy. The same people occur repeatedly; do not add these observations to the 60-photo experiment as independent people.

Production quality thresholds remain unchanged. The Standard profile still uses blur 80, original width/height at least 32 pixels, exposure limits, approximate pose gates, quality at least 0.45 and geometric alignment. The algorithm-purpose guide explains each method and why it was used.

[PAGEBREAK]

## 2 Fixed alternatives and actual failures

All three approaches receive exactly the same detections on the same 180 samples. The Standard and blur30 profiles run the full real quality function; basic processing only applies cheap gates and resizes passed crops.

| Approach | Accepted or passed | Rejected | Mean quality time per sampled frame |
| Standard blur 80 | 1364 | 5085 | 204.0 ms |
| Blur 30 parameter alternative | 1364 | 5085 | 199.8 ms |
| Basic gates and resize backup | 3323 | 3126 | 19.5 ms |

The basic backup omits landmark, pose and similarity alignment and does not produce a normalized tensor in this comparison. More accepted observations alone do not establish better recognition or usability. No thresholds were fitted to these frames.

Quality time is the sum of direct per-face function calls. It excludes video decoding, adapter detection, correctness checks and file writing. It is not full camera-to-output latency or real-time FPS. The earlier 81.9 ms photo figure includes different loading/validation/storage work and is not directly comparable. These sequential single runs have no repeated-trial uncertainty estimate.

### Overlapping Standard rejection reasons

| Reason | Face observations |
| too_small | 3066 |
| pose_yaw | 1383 |
| pose_unreliable | 366 |
| underexposed | 319 |
| landmarks_unavailable | 257 |
| pose_pitch | 217 |
| pose_roll | 51 |

Detected-box width has median 32.4 original pixels and height median 41.4. A face that is small in the source cannot regain lost detail by being enlarged to 112 pixels. Estimated pose also depends on generic head geometry and assumed intrinsics; these rejection counts do not prove that every rejected face is unusable.

[PAGEBREAK]

## 3 Correctness checks and a real decoding failure

Every accepted Standard and blur30 output was checked for RGB uint8 shape [112,112,3], contiguous float32 tensor shape [3,112,112], finite values in [-1,1], exact linear normalization and agreement with an independently recomputed affine warp of the original decoded frame. Every requested seek was checked against the reported decoded frame number, and decoded input pixels were unchanged after processing.

This video runner calls QualityProcessor directly. File-backed V1 descriptors, leases and separate-process transport remain covered by the existing 60-frame photo IPC check. No new SG03 recognition, identity matching or attendance process was run.

### Failure and correction

The first attempt stopped at its final requested frame, 22503, and is retained as incomplete. The MP4 index advertises 22504 frames, but explicit probes show frames 22500 through 22503 cannot be decoded; frame 22499 is readable. The runner now probes the endpoint before freezing the sample schedule and records this four-entry discrepancy. Any failure inside the selected schedule still aborts the run. The completed run decoded all 180 scheduled samples from 0 through 22499. The source video was not edited.

### Small upstream input-scale pilot

A separate exploratory check used six moments from the same clip. This evaluates the helper adapter's input scale; it does not rank SG01 detectors or establish detection accuracy.

| Adapter maximum side | Detected observations | Standard accepted | Mean detector forward time |
| 960 pixels | 215 | 42 | 183.5 ms |
| 1920 pixels | 226 | 58 | 722.5 ms |

Larger input changed the boxes and accepted counts and cost more CPU in this pilot. Without detection/usability labels, that is not proof of better accuracy. The main run retains the existing 960-pixel adapter setting for reproducibility. Pilot counts are not pooled with the main run.

[PAGEBREAK]

## 4 What to demonstrate and explain

1. Open OPEN_VIDEO_RESULTS.cmd. Choose one of the twelve fixed classroom moments. Explain that frame sampling spans the clip and repeated face observations are not unique students.
2. Select one accepted and one rejected observation. Show original ROI dimensions, blur, lighting, approximate pose and the explicit decision reason. For an accepted observation, show the aligned 112 by 112 RGB output.
3. Explain why Standard, blur30 and the basic backup have different responsibilities. Use their coverage and runtime counts without calling acceptance accuracy.
4. Show the versioned schemas and the existing separate-process report for interface evidence. The sampled-video run and photo IPC check establish different things.
5. Both subgroup members should trace the real function calls and state the remaining labels, calibration, SG03 and Jetson dependencies.

### Reproduce on this laptop

```powershell
.\RUN_VIDEO_EVALUATION.cmd
.\OPEN_VIDEO_RESULTS.cmd
# Another private local video:
.\.venv\Scripts\python.exe evaluation\video_evaluation.py --video "C:\path\clip.mp4"
```

The full rerun takes several minutes. Open the saved viewer during the seven-minute evaluation. The source code is evaluation/video_evaluation.py; no camera window or recording is started by this batch command.

### What is still needed

Classroom footage is available. Label approximately 100 to 200 varied crops for a pilot, with a second rater on a subset. The local quality_labels_to_complete.csv has blank decision/reason fields; predictions are not used as manual truth. Keep temporally adjacent samples in one split and obtain an independent session before making generalization claims. Test camera/pose calibration, measure paired SG03 recognition impact, and obtain actual SG06 Jetson/camera evidence.

### Evidence and source fingerprint

Aggregate evidence: documentation/SG02_Video_Results.json and SG02_Video_Comparison.csv. Private previews, diagnostics, selected tensors, source manifest and blank labels are in evaluation/results/video-20261024-174801. Existing photo and IPC reports remain separate and unchanged.

Source SHA256: 2de2ead8c4a3214816f60b6becfb94810bff9c0231dbbb0518d91fa7a1786b45

Only SG02 source, guides and aggregate numerical evidence belong in the subgroup publication. Classroom video and individual face artifacts stay on the laptop.

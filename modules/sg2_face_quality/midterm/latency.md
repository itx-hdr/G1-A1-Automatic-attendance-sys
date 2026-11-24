# SG-02 latency / FPS evidence

Group 1 / SG-02 - Muhammad Taha and Abdul Rehman.
These measurements were saved on **24 October 2026**, not newly measured
Jetson performance. Windows 11 CPU, Python 3.12.14, OpenCV 4.12.0
(opencv-python 4.12.0.88), NumPy 2.2.6, two OpenCV threads.

## 60-photo experiment

| Processing scope | Mean | Median | p95 |
|---|---:|---:|---:|
| Complete SG-02 frame: load, validate, process, write artifacts | 81.94 ms | 76.82 ms | 115.13 ms |

This excludes detector, recognition, display and camera/network delay.

| Direct per-face comparison | Mean latency | Accepted/basic passes out of 60 |
|---|---:|---:|
| Standard primary, blur 80 | 54.26 ms | 16 |
| Blur 30 parameter alternative | 45.78 ms | 19 |
| Basic gates and resize backup | 2.54 ms | 53 |

## Sampled classroom video

Same 180 sampled frames / 6,449 repeated observations, not unique people.

| Approach | Mean sum of quality calls per sampled frame | Accepted/basic passes |
|---|---:|---:|
| Standard primary | 204.04 ms | 1,364 |
| Blur 30 alternative | 199.79 ms | 1,364 |
| Basic gates and resize | 19.46 ms | 3,323 |

This excludes decoding, detection, storage and correctness checks. The sampled
frames are about five seconds apart; this is not continuous 25 FPS execution.
No camera-to-attendance, sustained FPS or physical Jetson benchmark is available.
Reciprocals of the listed times must not be presented as measured system FPS.
These sequential single runs have no repeated-trial uncertainty estimates.

Source evidence: [photo JSON](evidence/SG02_Results_Summary.json),
[photo comparison](evidence/SG02_Results_Comparison.csv),
[video comparison](evidence/SG02_Video_Comparison.csv).
Recovery coverage is separately preserved in
[recovery comparison](evidence/SG02_Recovery_Comparison.csv); no unrecorded
recovery latency is invented. The new demo replays saved inputs; its execution
time is not a replacement latency benchmark.

SG-01 / SG-03 / SG-06 handoff: use the scope above when budgeting the pipeline;
confirm actual shared-file lifetimes, target hardware and downstream timing.
Publishing this document is not proof that other subgroups have acknowledged it.

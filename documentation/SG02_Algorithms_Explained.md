# SG02 Algorithms Explained

What each algorithm does and why it was selected

CS477 Attendance Monitoring | 24 October 2026

The implemented SG02 method combines a small pretrained landmark network with explicit image-quality rules and geometric preprocessing. It does not train a new quality classifier, recognize students or decide attendance. This explanation was checked against the local source and the team repository main snapshot at commit 42da6149e46c3b6df822bf87c5d6d0ebc4431376. SG02 production files match that snapshot.

## Algorithm purpose and reason at a glance

| Algorithm or operation | Used for | Why it was used |
| YuNet pretrained CNN | Face boxes in the demo adapter and five landmarks inside SG02 | Small pinned model, working OpenCV CPU inference, and the five points needed for pose/alignment |
| Original size threshold | Reject faces below 32 pixels in width or height | Enlarging a tiny crop cannot recover missing facial detail |
| Laplacian variance | Measure blur and reject weak edge detail | Cheap, interpretable sharpness measure that runs before neural landmark inference |
| Mean gray and extreme-pixel fractions | Detect underexposure, overexposure and clipping | Mean brightness and saturated areas reveal different illumination failures |
| Intersection over Union matching | Associate the landmark candidate with the supplied detector box | Reduces the risk of using a neighboring person's landmarks |
| SQPnP with generic 3D points | Estimate yaw, pitch and roll from five landmarks | Uses the existing five-point output and OpenCV pose solver without another model |
| Normalized reprojection error | Check whether the estimated pose explains the observed landmarks | Rejects inconsistent geometry rather than trusting every numerical pose estimate |
| Weighted geometric mean | Combine blur, illumination, pose and size into one quality score | A very weak component cannot easily be hidden by a strong component |
| SVD similarity transform | Fit rotation, uniform scale and translation to a five-point template | Standardizes facial geometry while avoiding arbitrary perspective deformation |
| Bilinear affine warping | Produce the aligned 112 by 112 image | Samples the source at transformed coordinates to create a fixed recognition input |
| RGB conversion and linear normalization | Produce float32 CHW input in approximately [-1,1] | Matches the implemented SG03 MobileFaceNet input contract |

The selected system is a combination of these methods. Detector confidence, SG02 quality, SG03 similarity and SG04 vote agreement measure different things; none is interchangeable with a probability of correct identity.

[PAGEBREAK]

## 1 Cheap image quality checks

### Original pixel size and exact crop extraction

The face box is [x,y,width,height] in the original frame. Both detected width and height must be at least 32 pixels. The array crop starts at floor(x), floor(y), and ends at ceil(x+width), ceil(y+height). Bounds are validated before slicing.

Why: recognition needs actual facial detail. A 20 by 20 source face resized to 112 by 112 still contains only the original limited information. Floor/ceil preserves the intended ROI, while retaining fractional detector dimensions prevents rounding from manufacturing an eligible size. This is a geometric threshold rule, not a learned model.

### Laplacian variance for blur

Convert the ROI from BGR to grayscale, compute its Laplacian, then take the variance: blur_variance = Var(Laplacian(gray)). Low variance generally indicates little high-frequency edge structure. Standard rejects values below 80. ROIs larger than 256 pixels on their longest side are downsampled with area interpolation for this measurement only; small ROIs are not upscaled.

Why: it is fast, available in OpenCV, and yields an explainable numerical rejection. It lets SG02 reject obvious blur before running landmarks. Limitation: texture, noise, sharpening and resolution affect the value. The cutoff is provisional and must be assessed with manual usability labels. A noisy crop can have high variance without being useful for recognition.

### Mean intensity and exposure fractions

Compute mean grayscale intensity, the fraction of pixels at or below 10, and the fraction at or above 245. Reject mean below 45 or dark fraction above 0.65 as underexposed. Reject mean above 210 or bright fraction above 0.50 as overexposed.

Why: an average can hide a mixture of very dark and very bright regions; extreme-pixel fractions also expose clipping. These checks are inexpensive and interpretable. Limitation: lighting on a background, skin appearance and local shadows can affect measurements. This is not a trained illumination classifier.

### Why cheap checks run first

The order is size/blur/exposure, then landmarks, pose and alignment. Clearly failing crops avoid unnecessary model inference. A face rejected at this stage has no estimated pose; the current combined score becomes zero because pose evidence is missing. The reason list, rather than that zero alone, explains the decision.

Code: basic_metrics, hard_reasons and process_face in modules/sg2_face_quality/sg2_face_quality/quality.py; roi_bounds in geometry.py.

[PAGEBREAK]

## 2 Landmarks and geometric reliability

### YuNet five point landmark estimation

SG02 independently runs the pinned March 2023 YuNet model around the supplied face box. The contextual region expands each side by 0.35 of the box dimension, with a maximum landmark input side of 320. The confidence threshold is 0.6. Five points represent image-left eye, image-right eye, nose, and the two mouth corners. The model is 232589 bytes and its checksum is verified.

Why: the existing frozen SG01 interface supplies boxes and scores, so SG02 owns the landmark dependency it needs. Five points support both pose and similarity alignment, and the model already works with OpenCV on the PC. This is a practical selection, not measured proof that it is the best model on Jetson. The model was pretrained; no training occurred on the student database.

The separate demonstration adapter uses YuNet to find initial boxes with threshold 0.7 and a longest input side of 960. That helper is not the team's full SG01 implementation. OpenCV's FaceDetectorYN is configured with NMS threshold 0.3 to suppress overlapping detection proposals; NMS is separate from SG02's association check.

### Intersection over Union association

IoU = intersection area divided by union area. A landmark candidate must overlap the supplied face box by at least 0.3. Among eligible candidates, overlap is ranked before confidence. Landmark coordinates must be finite and inside the original image.

Why: the contextual crop can contain another person's face. An overlap gate reduces accidental substitution of nearby landmarks. Limitation: overlapping faces, poor upstream boxes and occlusion can still make association ambiguous. IoU does not establish identity.

### SQPnP head pose estimation

OpenCV solvePnP with SOLVEPNP_SQPNP estimates rotation and translation from generic 3D eye/nose/mouth points and observed 2D landmarks. Rotation is converted to yaw, pitch and roll. The default absolute limits are 45, 35 and 30 degrees respectively.

Why: it uses the available five landmarks and a built-in solver without requiring a new pose network. If intrinsics are not configured, focal length is assumed to equal the longest image dimension and the principal point is the image center. Generic head geometry and assumed intrinsics can bias the estimates. This is approximate pose, not calibrated ground truth.

### Reprojection consistency and alignment fit

The projected 3D points are compared with the measured 2D landmarks. RMS error divided by eye distance must be at most 0.12; invalid/backward-facing geometry is rejected. This expresses inconsistency relative to face scale. Two Front-labeled photos failed the pitch gate in the current run, illustrating why camera calibration and physical angle labels are needed.

Code: YuNetLandmarks.extract in landmarks.py; box_iou and estimate_pose in geometry.py.

[PAGEBREAK]

## 3 Quality alignment and normalization

### Weighted geometric mean quality score

Q = blur^0.35 * illumination^0.25 * pose^0.25 * size^0.15. All components are bounded in [0,1]. Blur uses min(1,sqrt(variance/300)); illumination measures distance from mean gray 127.5; size saturates at twice the minimum dimensions; pose multiplies nonnegative cosines of the three angles. Missing pose yields zero.

Why: a weak component reduces the total multiplicatively. This discourages strong size or brightness from masking poor pose or sharpness. The score must reach 0.45 after hard gates. Hard rejection is never overridden by a high score. Weights and limits are design choices needing labeled validation; Q is not a probability of correct recognition and excludes detector confidence.

### SVD based similarity alignment

The implementation centers the source and template landmarks, forms a cross-covariance matrix, and uses singular value decomposition with a reflection correction to fit rotation, uniform scale and translation. A two-by-three affine matrix maps the source landmarks toward the fixed five-point 112-pixel template. Excessive landmark fit residual rejects the face; the default residual limit is 12 output pixels.

Why: eyes, nose and mouth should appear in consistent positions for recognition. A similarity transform corrects in-plane rotation, scale and position without using extra freedom to distort the face. Limitation: it cannot reconstruct a hidden face side or turn a profile into a true frontal face. The template is labeled arcface_5point_scaled112 in code; that name does not mean this module runs ArcFace recognition.

### Bilinear warp and RGB conversion

OpenCV warpAffine uses linear interpolation to make a 112 by 112 BGR image, with black fill outside the source. It is converted to RGB. This performs geometric resampling, not image sharpening or detail recovery.

Why: a fixed shape and consistent channel order are required by the downstream model. OpenCV capture uses BGR, while the implemented SG03 model expects RGB.

### Float32 CHW linear normalization

For each RGB channel, tensor = (pixel - 127.5) / 127.5. The uint8 HWC [112,112,3] image becomes contiguous float32 CHW [3,112,112]. Pixel 0 maps to -1, 127.5 to 0 and 255 to 1.

Why: the inspected SG03 MobileFaceNet model uses this input format. This is fixed scaling, not per-face statistical standardization. Changing the SG03 model requires reconfirming size, layout and normalization; the metadata explicitly reports them.

Code: quality_score in quality.py; similarity_transform and align_and_normalize in geometry.py. Rejected faces publish no normalized artifacts.

[PAGEBREAK]

## 4 Why this primary approach was retained

The primary approach supplies all required SG02 outputs, interpretable rejection reasons and explicit geometry. The implemented backup keeps the same cheap size/blur/exposure checks and simply resizes a crop. It is a comparison baseline and does not silently replace the production path when landmarks fail.

| Approach | Original face decisions | Selection rationale |
| Standard blur 80 plus landmarks and alignment | 16 accepted and 44 rejected | Retained reproducible baseline; complete SG02 path; thresholds still provisional |
| Blur 30 plus the same geometry | 19 accepted and 41 rejected | Tested parameter alternative; more coverage does not establish better accuracy |
| Basic gates and resize | 53 passed and 7 rejected | Implemented cheap backup; omits pose rejection and geometric alignment |
| MediaPipe Face Landmarker | Researched only | Credible denser-geometry alternative; not installed or benchmarked in this package |

On the same original observations, measured process_face means were 54.26 ms Standard, 45.78 ms blur 30 and 2.54 ms basic backup. These single sequential runs have no uncertainty estimate; do not interpret the small Standard/blur30 difference as a stable speed result. No independent usability labels exist, so acceptance is coverage rather than classification accuracy. No Jetson benchmark was executed.

### Algorithms used only to create diagnostic inputs

The experiment runner applies Gaussian blur, pixel-intensity scaling for darkness, a bright intensity offset with clipping, and area downsampling for tiny faces. Real source boxes are propagated, with coordinates scaled for the size control. These are deliberate degradations used to test rejection; they are not production enhancement steps. Twenty cases per category produced all 80 expected reason hits, using the same 20 Front sources.

### Engineering tools support the algorithms

OpenCV and NumPy execute image/matrix operations. ONNX is the model format. JSON Schema validates contracts; ZeroMQ transports messages; immutable NumPy files and bounded leases carry pixels/tensors; SHA256 checks the model/source. unittest verifies correctness. These are libraries, formats or engineering mechanisms, rather than alternative face-quality algorithms.

### Optional reference screening is a separate task

The team board's open feasibility issue requests at least three credible candidate references and the supplied 100-point ranking. That is an additional Week 5 reference-search bonus task. It should not be confused with the Week 8 requirement to explain a primary approach and at least one backup/alternative. A parameter study and a simple backup are not three independently verified external reference implementations. The team review records the remaining screening work without inventing scores or execution claims.

[PAGEBREAK]

## 5 What to show for your SG02 evaluation

Show one accepted and one rejected original, controlled failures, the algorithm code, the alternative comparison, V1 messages and an accepted tensor. Explain coverage, latency, pose bias and the absence of independent usability labels.

| Subgroup | Evidence needed for your part | Why it matters |
| SG02 your subgroup | Working demo; algorithm rationale; alternative comparison; measured results; code and V1 schemas | Establishes the actual functionality and technical understanding assessed for your subgroup |
| SG01 upstream support | One real original BGR frame and its boxes/confidences in original pixel coordinates; agreed frame path and lifetime | Gives SG02 correct pixels and geometry without assigning SG01 detection work to SG02 |
| SG03 downstream support | Confirmed RGB CHW float32 [3,112,112], normalization and lease handling; ideally one accepted SG02 output consumed | Establishes compatibility. A recognition-impact claim additionally needs a real paired recognition experiment |
| SG06 shared support | Dated Jetson boot/environment and target camera evidence, plus deployment blockers | Supports the shared hardware-readiness marks; a laptop camera result does not prove target readiness |

Source inspection confirms that SG03 expects SG02's tensor format; it is not a new SG03 run. The local demo uses a detector adapter and validating consumer. Week 8 permits this PC/saved-input prototype; replace helpers with real neighbors when available. SG04/SG05 internals are outside your SG02 demonstration.

Your SG02 card was Todo and unassigned when inspected. Code, guides and aggregate results are now on sg2-face-quality. Paired SG03 impact and named ownership remain follow-up. Private video and face data stay local.

### A concise answer for the evaluator

SG02 uses Laplacian variance for blur, brightness statistics for illumination, original dimensions for detail, YuNet for five landmarks, SQPnP for approximate pose, a weighted geometric mean for quality, and an SVD similarity transform plus RGB normalization for a consistent SG03 input. These methods were selected because they give a reproducible CPU prototype with interpretable failures and compatible outputs. Their thresholds and pose assumptions still need classroom validation.

### Sources and code evidence

The reviewed snapshot and provenance are in reference/team_repository_snapshot. Current SG02 source is under modules/sg2_face_quality/sg2_face_quality. Photo and sampled-video evidence is in the evaluation guide and SG02_Classroom_Video_Report.pdf.

- Team source at reviewed commit: https://github.com/itx-hdr/G1-A1-Automatic-attendance-sys/tree/42da6149e46c3b6df822bf87c5d6d0ebc4431376
- OpenCV YuNet API and landmarks: https://docs.opencv.org/4.12.0/d0/dd4/tutorial_dnn_face.html
- OpenCV pose solver: https://docs.opencv.org/4.12.0/d5/d1f/calib3d_solvePnP.html
- Researched MediaPipe alternative: https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker/python

The initial review was read only. Only SG02 source, guides and aggregate results were subsequently published.

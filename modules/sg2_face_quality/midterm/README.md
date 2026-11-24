# Group 1 - SG-02 post-midterm submission

Members: **Muhammad Taha and Abdul Rehman**. Prepared **23 November 2026**.
CS-477 Computer Vision | SEECS CV Face-Off 2026.

SG-02 performs face quality assessment, pose checks, alignment and preprocessing.
It receives SG-01 original-coordinate boxes and publishes accepted RGB images
and float32 CHW tensors for SG-03. It does not identify students or mark attendance.

## Primary and backup choices

**Primary: Standard SG-02.** Native size, Laplacian blur and exposure gates;
pinned YuNet five-point landmarks; approximate SQPnP pose/reprojection checks;
quality score; five-point similarity alignment; RGB 112 x 112 and CHW float32
normalization `(pixel - 127.5) / 127.5`. Selected for explicit rejection reasons,
consistent original-pixel evidence and a defined SG-03 output contract.

**Backup: basic gates plus resize.** Uses size/blur/exposure checks, then resizes
the ROI. It is inexpensive and executable in the comparison runner, but omits
pose validation and geometric alignment. It never silently substitutes an
unaligned image for a certified primary output.

**Additional opt-in alternative: classroom recovery.** Context, enlarged,
CLAHE and rotated landmark retries, alignment checks and bounded gamma.
Its pose thresholds are wider (60/50/85 degrees versus 45/35/30); higher
acceptance does not establish better recognition or quality accuracy.

## Submission files

- [README_mid_evaluation.md](README_mid_evaluation.md): byte-preserved evaluation
  README from the prepared 27 October folder. This is the surviving presentation
  material, not proof of the exact screen displayed at the midterm.
- [code/README.md](code/README.md): setup, model download, execution and verification.
- [latency.md](latency.md): measured CPU latency and explicit measurement boundaries.
- [demo_link.md](demo_link.md): newly created demo, scope and recording provenance.
- [AI_OPEN_SOURCE_DISCLOSURE.md](AI_OPEN_SOURCE_DISCLOSURE.md): AI and source disclosure.
- [project_board.csv](project_board.csv): named ownership, status, blockers and evidence.
- [evidence/](evidence/): anonymous historical aggregate results and current checks.
- [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json): exact source-copy hashes.

## Evidence and limits

The preserved 27 October run processed 11 curated inputs / 43 repeated face
observations: Standard 10 accepts, recovery 19, basic backup 24. All 29 accepted
Standard/recovery image/tensor pairs were checked against source warps and
normalization. These are configured quality decisions, not recognition accuracy.
Historical suites overlap; the 25-, 33-, 35- and 46-test milestones must not be
added together. Current package checks are recorded separately in evidence/.

No independent usability/physical-pose labels, calibrated camera intrinsics,
physical Jetson timing or sustained all-subgroup runtime execution is claimed.
Private image inputs are supplied separately to authorized evaluators.

## AI-generated and open-source code

OpenAI **ChatGPT / Codex** assisted with code, explanations, packaging,
verification scripts and the new demo. See the full
[disclosure and source links](AI_OPEN_SOURCE_DISCLOSURE.md). This does not
establish individual authorship; both members must review and understand it.

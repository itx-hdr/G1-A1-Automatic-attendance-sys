# SG2 desktop execution and VS Code debugging

This entry point processes the original image pixels with the existing SG2
Standard and opt-in recovery pipelines, then displays actual input/output images
and rejection reasons in a native OpenCV window. It creates no web pages and
starts no server. It uses supplied SG1-style boxes and does not execute student
identification, attendance or neighboring runtime services.

## Prepared evaluation laptop

Open `SG02_Evaluation.code-workspace` in `SG-02 (Evaluation)` and select
**SG2 Desktop - Run and inspect results** in Run and Debug. Press F5.
The Python Debugger extension launches `Code/evaluation/desktop_demo.py` with
the local `.venv`. Eleven private inputs are processed; the native window shows
the original image, quality boxes, original crop, Standard output, recovery
output, resize-only backup, numeric measurements and rejection reasons.
The program pauses once after showing its results. In VS Code inspect `summary`
and `session.records`, then press F5 to continue the responsive window.
Choose **Run without pausing** for an uninterrupted presentation.

Keyboard controls in the native image window:

- N/P: next/previous input.
- J/K: next/previous observation within that input.
- 1/2: Standard/recovery boxes over the source image.
- R: run the inputs again into a fresh archived session.
- Q or Escape: exit.

The prepared folder also has `RUN_DESKTOP_DEMO.cmd` for normal console execution.
No webcam or network connection is needed for the saved-input run.

## GitHub checkout or Jetson Linux

Install the SG2 core package/dependencies and checksum-verified YuNet model.
See `JETSON_SETUP.txt`. Privately supply an `Inputs/cases.json` manifest and its
images; they are deliberately absent from GitHub. `cases.example.json` documents
the manifest shape. Its rectangle is an example placeholder, not a detector
result or measured test fixture. Replace it with original-coordinate boxes
from the upstream detector and actual local images.

From the repository root, run:

```bash
python evaluation/desktop_demo.py --manifest Inputs/cases.json --input-root .
```

For F5 debugging, open `evaluation/SG2_Desktop.code-workspace`, select the correct
local Python interpreter and use its Run and Debug configuration. On a Jetson,
the native GUI requires a working desktop display; `--no-gui` processes/saves
the same results without opening windows. Recreate the Python environment on
the target. The Windows `.venv` and `.cmd` files are not Linux installations.

## Actual outputs and compatibility

Each run has a new directory containing `Summary.json`, `Results.json`,
`Metrics.csv`, `Desktop_View.png`, original/accepted PNG crops and technical
SG1-style input / SG2 output JSONL plus immutable arrays. All accepted image
and normalized-pixel pairs are checked against the source affine warp and
normalization before they are displayed. Rejections have no accepted image
or normalized artifact. A `Debug_Session.json` records whether an attached
debugger was present when the results were shown.

```bash
python evaluation/run_quality_checks.py
python evaluation/verify_team_compatibility.py --team-archive path/to/team-main.zip --commit FULL_MAIN_SHA --run-dir path/to/desktop-run
```

The quality runner writes plain text and JSON. It covers SG2 quality, geometry,
recovery, storage and mock IPC only. The compatibility checker compares adjacent
contracts and Standard source/defaults against an explicitly supplied source
archive, validates actual SG2 metadata and pixel artifacts, and exercises
malformed normalization/layout controls. It writes plain text and JSON.
It does not claim live all-subgroup or physical Jetson integration.

## Comparison with the previously published version

The previous SG2 branch already contains Standard and recovery algorithms.
This update improves native presentation, debugger configuration and repeatable
quality/contract verification. It is not a newly demonstrated accuracy gain.
The fresh desktop run reproduced all 43 previous Standard/recovery decisions,
rejection reasons, metrics and quality scores. All 29 accepted PNG pairs are
byte-identical to the earlier run: 10 Standard and 19 recovery.

The 27 October Windows CPU run processed 11 images / 43 repeated observations:
Standard 10 pass / 33 reject; recovery 19 pass / 24 reject; basic backup 24 gate
passes / 19 reject. All four severe control reasons, all 33 quality tests and
all 13 compatibility checks passed. Counts overlap previous experiments and
are not additive. Recovery uses wider explicit pose tolerances; nine additional
quality passes are not proof of reconstructed hidden detail or recognition
accuracy. Localized glare/shadow handling and physical Jetson execution remain
unverified. `DESKTOP_EVIDENCE.json` contains anonymous aggregates and source hashes.

Update history: 27 October 2026 - added the native desktop run, VS Code F5
configurations and text/JSON checks; executed through the attached VS Code
debugger on the prepared laptop; verified case navigation and a blur rejection
in the live desktop window. Source, instructions and anonymous aggregates are
prepared for the SG2 branch. Private photos, per-observation records, face
images/arrays, model weights, environments and screenshots remain local.

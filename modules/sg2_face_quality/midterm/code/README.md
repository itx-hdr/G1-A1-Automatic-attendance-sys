# Standalone SG-02 submission code

Run commands from this `code/` directory. Python 3.10+ is required; the preserved
measured environment used Python 3.12.14 on Windows CPU. Recreate the environment
on each machine; this is not a copied Windows environment or Jetson installation.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pip install --no-deps -e modules/sg2_face_quality
.venv\Scripts\python.exe -m sg2_face_quality download-model
.venv\Scripts\python.exe evaluation/run_quality_checks.py --output-dir run_outputs/checks
.venv\Scripts\python.exe evaluation/desktop_demo.py --manifest Inputs/cases.json --input-root . --output-dir run_outputs/demo
```

On Linux/macOS use `.venv/bin/python` in place of `.venv\Scripts\python.exe`.
Installation and the initial model download need network access. The model URL
and SHA256 are pinned in `modules/sg2_face_quality/sg2_face_quality/model.py`.
Keep the editable install because the model lives alongside the module source.
The small model is not embedded in this source-only publication.

Privately provide `Inputs/cases.json` and the referenced local images. The
structure is illustrated in `evaluation/cases.example.json`: a JSON list with
`id`, `input`, `kind`, and `faces` (`bbox: [x,y,width,height]`, `confidence`).
Replace the placeholder box with genuine upstream original-pixel coordinates.
The example is not a measured test image or detector result. `--no-gui` saves
the same results without opening a window; use it on machines without a display.

The saved-input runner compares primary, recovery and backup using real SG-02
code. Supplied SG-01-style boxes are not a run of the team's SG-01 detector.
Output includes PNG comparisons, Summary.json, Results.json, Metrics.csv, V1
JSONL and private tensors. Do not publish generated per-person outputs.
N/P changes case; J/K changes face; 1/2 selects Standard/recovery; Q exits.

The quality suite covers geometry, normalization, storage, schemas, recovery
and mock IPC. It does not prove identity accuracy or run neighboring services.
Historical CPU timings are in `../latency.md`; rerun time is hardware-dependent.
No CUDA, TensorRT, PyTorch or ONNX Runtime is required by this SG-02 implementation.
